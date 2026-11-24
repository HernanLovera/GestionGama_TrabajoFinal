"""
Pruebas de rendimiento del alta de cada módulo (RNF-12) — Gestión Gama.

RNF-12 pide un tiempo de respuesta menor a 5 segundos. Cada prueba mide el alta
de un módulo por su pantalla real, con la base ya cargada con el volumen de
D-1297: 1000 productos, 500 ventas, 200 clientes, 100 proveedores, 1000 logs y
100 usuarios. Se mide desde que el usuario toca el botón que confirma el alta
hasta que recibe la respuesta, con todo lo que esa operación dispara: los
correos, los anuncios y las tareas (que en las pruebas se ejecutan en el
momento, dentro del pedido). Informes y auditoría no se miden: su generación
corre en segundo plano y le llega al usuario por correo (respuesta 1246).

Son pruebas de rendimiento: el tiempo es lo que se controla. Además, cada una
verifica que el alta se haya hecho, para que un alta rápida pero fallida no
pase.

El volumen se carga una sola vez para todas (respuesta del autor 1239 b), con
las operaciones reales del sistema, antes de empezar a medir. Queda dentro de
una transacción que se deshace al final: cada prueba deshace su alta al
terminar, así que ninguna afecta a la siguiente, y al final no queda nada.

Cada caso está documentado en el documento de pruebas de su módulo.
"""

import json
import re
import time
from datetime import datetime, timedelta
from decimal import Decimal
from html import unescape

import pytest
from django.core import mail
from django.db import transaction
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from apps.auditoria.models import LogAuditoria
from apps.auditoria.servicios import registrar_log
from apps.clientes.models import Cliente
from apps.descuentos.models import DescPorPlazo
from apps.inventario.auditoria import del_producto
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.pedidos.models import Pedido
from apps.proveedores.models import Proveedor
from apps.proveedores.tests.catalogos import xlsx
from apps.roles.models import Permiso, Rol
from apps.usuarios.models import Registro, Usuario
from apps.usuarios.tests.ayudantes import CONTRASENA, crear_usuario
from apps.ventas.models import Venta

LIMITE = 5  # segundos (RNF-12)


# ---------------------------------------------------------------------------- ayudas


def medir(django_capture_on_commit_callbacks, enviar):
    """
    Ejecuta el pedido que confirma el alta, con lo que se dispara al terminar
    de guardar (correos, anuncios, tareas), y devuelve la respuesta y los
    segundos que tardó.
    """
    inicio = time.perf_counter()
    with django_capture_on_commit_callbacks(execute=True):
        respuesta = enviar()
    return respuesta, time.perf_counter() - inicio


def post(cliente, nombre, datos=None, args=()):
    """Un botón de una ventana (pedido de HTMX)."""
    return cliente.post(reverse(nombre, args=args), datos or {}, HTTP_HX_REQUEST="true")


def texto(respuesta):
    """El texto visible, en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode().lower())
    return re.sub(r"\s+", " ", unescape(sin_etiquetas))


def ocultos(respuesta):
    """Los datos que la confirmación reenvía ocultos (sin el token), por nombre."""
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input\b[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"',
        respuesta.content.decode(),
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(unescape(valor))
    return encontrados


def mes_anterior(dia, meses):
    """El primer día del mes que está tantos meses antes del de ese día."""
    total = dia.year * 12 + dia.month - 1 - meses
    return dia.replace(year=total // 12, month=total % 12 + 1, day=1)


# ---------------------------------------------------------------------------- el volumen


def cargar_volumen():
    """
    Carga el volumen de D-1297 con las operaciones reales del sistema y
    devuelve lo que las pruebas necesitan.
    """
    from apps.ventas.tests.conftest import vender

    FormulaCalculo.obtener_formula()
    clasificaciones = {
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="Estándar"),
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "tamano": Tamano.objects.create(nombre="6x40 mm"),
    }

    # 100 usuarios: la gerente y 99 empleados. Además, una cuenta pendiente.
    gerente = crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )
    empleados = [
        crear_usuario(roles=Rol.objects.filter(pk=2), nombre_usuario=f"Empleado {numero}")
        for numero in range(1, 100)
    ]
    registro = Registro.registrar(
        "María",
        "Gómez",
        "35987654",
        "maria.gomez@correo.com",
        "3758456677",
        "Belgrano 1234",
        CONTRASENA,
    )
    maria = Registro.confirmar(registro.codigo())

    # 1000 productos, con stock para las ventas.
    productos = [
        ProductoEmpaquetado.crear(
            nombre=f"Caja de tornillos 6x40 n.º {numero}",
            cod_producto=f"REN{numero:04d}",
            tipo_medicion="Unidades",
            precio_compra=Decimal("100.00") + numero,
            es_fraccionable=False,
            es_expirable=False,
            cant_paquete=Decimal("100"),
            cant_reposicion=20,
            cant_stock=Decimal("1000"),
            umbral_minimo=10,
            **clasificaciones,
        )
        for numero in range(1, 1001)
    ]

    # 1000 logs: el alta de cada producto, con la forma que guarda el sistema.
    for producto in productos:
        registrar_log("Alta de producto", gerente, None, del_producto(producto))

    # 100 proveedores; Pérez, con un catálogo de los 1000 productos.
    perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
    filas = [(f"P-{numero:04d}", producto.nombre, 90) for numero, producto in enumerate(productos)]
    perez.cargar_catalogo(xlsx(filas))
    for numero in range(1, 100):
        Proveedor.crear(f"Proveedor {numero}", f"ventas{numero}@proveedor.com.ar", "", "")

    # 200 clientes: cada nombre con cada apellido.
    nombres = ["Carla", "Diego", "Elena", "Fabián", "Gloria", "Hugo", "Inés", "Julián"]
    nombres += ["Laura", "Mateo"]
    apellidos = ["Acosta", "Benítez", "Cabrera", "Díaz", "Escobar", "Fernández", "Giménez"]
    apellidos += ["Herrera", "Ibáñez", "Juárez", "Ledesma", "Medina", "Núñez", "Ortiz"]
    apellidos += ["Paz", "Quiroga", "Romero", "Sosa", "Torres", "Vera"]
    for numero, (nombre, apellido) in enumerate(
        ((n, a) for n in nombres for a in apellidos), start=1
    ):
        Cliente.crear(
            nombre,
            apellido,
            str(20000000 + numero),
            f"cliente{numero}@correo.com",
            "3758421100",
        )

    # 500 ventas en los dos meses terminados, de los empleados.
    hoy = timezone.localdate()
    desde = mes_anterior(hoy, 2)
    for numero in range(500):
        dia = desde + timedelta(days=numero % 59)
        cuando = timezone.make_aware(datetime(dia.year, dia.month, dia.day, 10))
        producto = productos[numero % 1000]
        vender(empleados[numero % 99], [(producto.cod_producto, Decimal("1"))], cuando)

    return {
        "gerente": gerente,
        "maria": maria,
        "perez": perez,
        "productos": productos,
        "clasificaciones": clasificaciones,
    }


@pytest.fixture(scope="module")
def volumen(django_db_setup, django_db_blocker, tmp_path_factory):
    """
    El volumen, cargado una vez para todas las pruebas, dentro de una
    transacción que se deshace al final. Los archivos van a una carpeta
    temporal.
    """
    with (
        django_db_blocker.unblock(),
        override_settings(MEDIA_ROOT=str(tmp_path_factory.mktemp("rendimiento"))),
    ):
        with transaction.atomic():
            datos = cargar_volumen()
            assert (
                ProductoEmpaquetado.objects.count(),
                Venta.objects.count(),
                Cliente.objects.count(),
                Proveedor.objects.count(),
                LogAuditoria.objects.filter(operacion="Alta de producto").count(),
                Usuario.objects.filter(estado="Activo").count(),
            ) == (1000, 500, 200, 100, 1000, 100)
            yield datos
            transaction.set_rollback(True)


@pytest.fixture
def gerente(db, client, volumen):
    """La sesión de la gerente, con el correo vacío."""
    client.force_login(volumen["gerente"])
    mail.outbox.clear()
    return client


# ############################################################################
# EL RENDIMIENTO DEL ALTA DE CADA MÓDULO — RNF-12, D-1297
# ############################################################################


class TestElRendimientoDeLasAltas:
    def test_el_alta_de_un_producto(self, gerente, volumen, django_capture_on_commit_callbacks):
        """[CP-2267]"""
        clasificaciones = volumen["clasificaciones"]
        datos = {
            "cod_producto": "NUE001",
            "nombre": "Caja de tornillos 8x60",
            "tipo_medicion": "Unidades",
            "cant_paquete": "100",
            "cant_stock": "40",
            "precio_compra": "1000.00",
            "umbral_minimo": "10",
            "cant_reposicion": "20",
            **{campo: valor.pk for campo, valor in clasificaciones.items()},
        }
        assert "está seguro" in texto(post(gerente, "inventario:confirmar_agregar", datos))

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(gerente, "inventario:aplicar_agregar", datos),
        )

        assert segundos < LIMITE, f"el alta tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert ProductoEmpaquetado.objects.get(cod_producto="NUE001").precio_venta == Decimal(
            "2240.00"
        )

    def test_el_alta_de_un_proveedor(self, gerente, django_capture_on_commit_callbacks):
        """[CP-2268]"""
        datos = {
            "nombre_proveedor": "López Herramientas",
            "correo_proveedor": "contacto@lopez.com",
            "direccion_proveedor": "Av. Belgrano 456, Salta",
            "telefono_proveedor": "3874555666",
        }
        confirmacion = post(gerente, "proveedores:confirmar_agregar_proveedor", datos)
        assert "está seguro" in texto(confirmacion)

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(gerente, "proveedores:aplicar_agregar_proveedor", ocultos(confirmacion)),
        )

        assert segundos < LIMITE, f"el alta tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert Proveedor.objects.get(correo_proveedor="contacto@lopez.com").baja is False

    def test_la_confirmacion_de_un_registro(
        self, gerente, volumen, django_capture_on_commit_callbacks
    ):
        """[CP-2269]"""
        maria = volumen["maria"]

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(gerente, "usuarios:aplicar_confirmar_solicitud", args=[maria.pk]),
        )

        assert segundos < LIMITE, f"el alta tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert Usuario.objects.get(pk=maria.pk).estado == "Activo"
        assert [correo.to for correo in mail.outbox] == [["maria.gomez@correo.com"]]

    def test_el_alta_de_un_rol(self, gerente, django_capture_on_commit_callbacks):
        """[CP-2270]"""
        permisos = Permiso.objects.filter(
            nombre__in=["ventas.ver_ventas", "inventario.ver_inventario"]
        )
        datos = {
            "nombre_rol": "Supervisor",
            "descripcion": "Controla el local.",
            "permisos": [p.pk for p in permisos],
        }
        confirmacion = post(gerente, "roles:confirmar_agregar_rol", datos)
        assert 'dar de alta el rol "supervisor"' in texto(confirmacion)

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(gerente, "roles:aplicar_agregar_rol", ocultos(confirmacion)),
        )

        assert segundos < LIMITE, f"el alta tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert set(Rol.objects.get(nombre_rol="Supervisor").permisos.all()) == set(permisos)

    def test_el_registro_de_una_venta(self, gerente, django_capture_on_commit_callbacks):
        """[CP-2271]"""
        ventana = gerente.get(reverse("ventas:registrar_venta"), HTTP_HX_REQUEST="true")
        cargada = post(
            gerente,
            "ventas:agregar_producto",
            {
                "cargas": ventana.context["cargas"],
                "codigo": "REN0001",
                "cantidad": "2",
                "metodo_de_pago": "Efectivo",
                "comentario": "",
            },
        )
        assert json.loads(cargada.context["cargas"]) == [["REN0001", "2"]]
        confirmacion = post(
            gerente,
            "ventas:confirmar_venta",
            {"cargas": cargada.context["cargas"], "metodo_de_pago": "Efectivo", "comentario": ""},
        )
        comprobante = confirmacion.context["comprobante"]

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(
                gerente,
                "ventas:cobrar_venta",
                {"comprobante": comprobante, "cobro_efectuado": "on"},
            ),
        )

        assert segundos < LIMITE, f"el registro tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = Venta.objects.get(cod_venta="VTA-00000501")
        assert (venta.estado, venta.precio_total) == ("Exitosa", Decimal("452.48"))

    def test_el_alta_de_un_descuento_por_plazo(
        self, gerente, volumen, django_capture_on_commit_callbacks
    ):
        """[CP-2272]"""
        hoy = timezone.localdate()
        elegidos = volumen["productos"][:2]
        datos = {
            "nombre_desc": "Verano",
            "porcentaje_desc": "20",
            "fecha_inicio": hoy.strftime("%d/%m"),
            "fecha_finalizacion": (hoy + timedelta(days=30)).strftime("%d/%m"),
            "productos": [p.pk for p in elegidos],
        }
        assert "está seguro" in texto(post(gerente, "descuentos:confirmar_plazo", datos))

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(gerente, "descuentos:aplicar_plazo", datos),
        )

        assert segundos < LIMITE, f"el alta tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Refresh") == "true"
        descuento = DescPorPlazo.objects.get(nombre_desc="Verano")
        assert {p.pk for p in descuento.productos.all()} == {p.pk for p in elegidos}
        # La promoción les llega a los 200 clientes.
        assert len(mail.outbox) == 200

    def test_la_creacion_de_un_pedido(self, gerente, volumen, django_capture_on_commit_callbacks):
        """[CP-2273]"""
        perez = volumen["perez"]
        filas = list(
            perez.catalogo.items.filter(cod_producto__in=["REN0001", "REN0002"]).order_by(
                "cod_producto"
            )
        )
        assert len(filas) == 2
        post(gerente, "pedidos:productos_pedido", {"proveedor": perez.pk})
        confirmacion = post(
            gerente,
            "pedidos:confirmar_pedido",
            {"proveedor": perez.pk, "filas": [f.pk for f in filas], "cantidades": ["20", "20"]},
        )
        assert "total: $ 3.600,00" in texto(confirmacion)

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(gerente, "pedidos:aplicar_pedido", ocultos(confirmacion)),
        )

        assert segundos < LIMITE, f"el pedido tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Redirect") == reverse("pedidos:pedidos")
        assert Pedido.objects.get().estado_pedido == "Pendiente"
        assert [correo.to for correo in mail.outbox] == [["ventas@perez.com.ar"]]

    def test_el_alta_de_un_cliente(self, gerente, django_capture_on_commit_callbacks):
        """[CP-2274]"""
        datos = {
            "nombre_cliente": "Carlos",
            "apellido_cliente": "Benítez",
            "dni_cliente": "28456789",
            "correo_cliente": "carlos.benitez@correo.com",
            "telefono_cliente": "3758421100",
        }
        confirmacion = post(gerente, "clientes:confirmar_agregar_cliente", datos)
        assert "está seguro" in texto(confirmacion)

        respuesta, segundos = medir(
            django_capture_on_commit_callbacks,
            lambda: post(gerente, "clientes:aplicar_agregar_cliente", ocultos(confirmacion)),
        )

        assert segundos < LIMITE, f"el alta tardó {segundos:.2f} segundos"
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert Cliente.objects.filter(dni_cliente="28456789").exists()
        assert [correo.to for correo in mail.outbox] == [["carlos.benitez@correo.com"]]
