"""
Pruebas de la modificación del precio de compra en masa — Gestión Gama.

Pruebas de integración: cada una usa la pantalla con el cliente de pruebas de
Django, como lo haría el navegador, y verifica lo que recibe el usuario, lo que
queda en la base (los precios, el historial de los productos, el log) y la
notificación.

Fuentes: el pedido del autor del 24/11/2026 y sus decisiones D-1283 a D-1293
(docs/Inventario/pruebas/PRUEBAS_inventario_precio_en_masa.md), con D-1256,
D-1258 y D-1282.

Los nombres nuevos: las direcciones inventario:mostrar_precio_en_masa (la
ventana), inventario:confirmar_precio_en_masa ("Aceptar": pide la
confirmación), inventario:volver_precio_en_masa ("Cancelar" en la
confirmación) e inventario:aplicar_precio_en_masa ("Confirmar"); los campos
ajuste ("aumentar" o "disminuir"), porcentaje, categoria, subcategoria,
subcategoria_2, marca, modelo, tamano (vacío es "---", "todos" es "Todos") y
password; el dato "form" que la pantalla entrega a la plantilla; y el permiso
inventario.modificar_precio_en_masa.
"""

import html
import re
from datetime import datetime
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.auditoria.presentacion import instancias_del_log
from apps.inventario.models import (
    Categoria,
    HistorialProducto,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    ProductoFraccionado,
    Tamano,
)
from apps.notificaciones.models import Notificacion, UsuarioNotificacion
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import CONTRASENA, crear_usuario

pytestmark = pytest.mark.django_db

URL_VENTANA = "inventario:mostrar_precio_en_masa"
URL_ACEPTAR = "inventario:confirmar_precio_en_masa"
URL_CANCELAR = "inventario:volver_precio_en_masa"
URL_CONFIRMAR = "inventario:aplicar_precio_en_masa"
URL_INVENTARIO = "inventario:inventario"

NINGUNO = "Ningún producto cumple con los filtros elegidos."
EXITO = "Precio de compra de {} productos modificado con éxito."
FALLA = "No se pudo modificar el precio de compra. Intente nuevamente."
SIN_ACCESO = "no tiene acceso"
FILTROS = ("categoria", "subcategoria", "subcategoria_2", "marca", "modelo", "tamano")


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """Lo que ve el usuario, sin etiquetas, con los espacios simples."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas)).strip()


def datos(ajuste="aumentar", porcentaje="10", password=None, **filtros):
    """Lo que envía la ventana: el ajuste, el porcentaje y los filtros ("---" si no se eligen)."""
    enviados = {"ajuste": ajuste, "porcentaje": porcentaje}
    enviados.update({campo: "" for campo in FILTROS})
    enviados.update({campo: str(valor) for campo, valor in filtros.items()})
    if password is not None:
        enviados["password"] = password
    return enviados


def enviar(cliente, url, **kwargs):
    return cliente.post(reverse(url), datos(**kwargs), HTTP_HX_REQUEST="true")


def aplicar(cliente, django_capture_on_commit_callbacks, **kwargs):
    """Acepta y confirma con la contraseña (la de los usuarios de prueba)."""
    with django_capture_on_commit_callbacks(execute=True):
        return enviar(cliente, URL_CONFIRMAR, password=CONTRASENA, **kwargs)


def precios(codigo):
    """(precio de compra, precio de venta) del empaquetado."""
    producto = ProductoEmpaquetado.objects.get(cod_producto=codigo)
    return producto.precio_compra, producto.precio_venta


def venta_de(codigo):
    return ProductoFraccionado.objects.get(cod_producto=codigo).precio_venta


def todos_los_precios():
    return {
        p.cod_producto: (p.precio_compra, p.precio_venta) for p in ProductoEmpaquetado.objects.all()
    } | {f.cod_producto: f.precio_venta for f in ProductoFraccionado.objects.all()}


def errores(respuesta):
    return respuesta.context["form"].errors


# ---------------------------------------------------------------------------- datos


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez: tiene el permiso nuevo (D-1284)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def martin(db):
    """El empleado Martín Sosa: no tiene el permiso nuevo."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
    )


@pytest.fixture
def cliente(client, gerente, martin):
    client.force_login(gerente)
    return client


@pytest.fixture
def catalogo(db):
    """Las clasificaciones y los productos de la sección 1 del documento."""
    herramientas = Categoria.objects.create(nombre="Herramientas")
    manuales = Categoria.objects.create(nombre="Manuales", padre=herramientas)
    destornilladores = Categoria.objects.create(nombre="Destornilladores", padre=manuales)
    electricas = Categoria.objects.create(nombre="Eléctricas", padre=herramientas)
    fijaciones = Categoria.objects.create(nombre="Fijaciones")
    tramontina = Marca.objects.create(nombre="Tramontina")
    bahco = Marca.objects.create(nombre="Bahco")
    modelo = Modelo.objects.create(nombre="Estándar")
    tamano = Tamano.objects.create(nombre="Único")

    def empaquetado(codigo, nombre, categoria, marca, compra, **extra):
        return ProductoEmpaquetado.crear(
            **{
                "nombre": nombre,
                "cod_producto": codigo,
                "marca": marca,
                "modelo": modelo,
                "categoria": categoria,
                "tamano": tamano,
                "tipo_medicion": "Unidades",
                "precio_compra": Decimal(compra),
                "es_fraccionable": False,
                "es_expirable": False,
                "cant_paquete": Decimal("100"),
                "cant_reposicion": 20,
                "cant_stock": Decimal("40"),
                "umbral_minimo": 10,
                **extra,
            }
        )

    empaquetado("MAR001", "Martillo carpintero 500 g", manuales, tramontina, "5000.00")
    empaquetado("DES001", "Destornillador plano 6 mm", destornilladores, tramontina, "1200.00")
    empaquetado("TAL001", "Taladro percutor 650 W", electricas, bahco, "45000.00")
    empaquetado(
        "TOR001",
        "Caja de tornillos 6x40",
        fijaciones,
        bahco,
        "1000.00",
        es_fraccionable=True,
        cod_fraccionable="TOR001F",
    )
    empaquetado("CLV001", "Caja de clavos 2 pulgadas", fijaciones, tramontina, "833.33")
    empaquetado("LLA001", 'Llave francesa 10"', manuales, tramontina, "7000.00").dar_baja()
    empaquetado("PIN001", "Pincel 2 pulgadas", manuales, tramontina, "0.00")
    return {
        "herramientas": herramientas.pk,
        "manuales": manuales.pk,
        "destornilladores": destornilladores.pk,
        "electricas": electricas.pk,
        "fijaciones": fijaciones.pk,
        "tramontina": tramontina.pk,
        "bahco": bahco.pk,
    }


# ############################################################################
# 1. EL BOTÓN, EL PERMISO Y LA VENTANA — D-1283, D-1284
# ############################################################################


class TestElBotonYLaVentana:
    def test_el_boton_y_la_ventana(self, cliente, catalogo):
        """[CP-2248]"""
        # Paso 1: el botón en la pantalla de inventario.
        pantalla = cliente.get(reverse(URL_INVENTARIO)).content.decode()
        assert reverse(URL_VENTANA) in pantalla
        assert "Modificar precio en masa" in pantalla

        # Paso 2: la ventana, en su estado inicial.
        respuesta = cliente.get(reverse(URL_VENTANA), HTTP_HX_REQUEST="true")
        assert respuesta.status_code == 200
        form = respuesta.context["form"]
        assert form["ajuste"].value() == "aumentar"
        assert not form["porcentaje"].value()
        for campo in FILTROS:
            assert not form[campo].value(), campo
        contenido = texto(respuesta)
        for rotulo in ("Modificar precio en masa", "Aumentar", "Disminuir", "Aceptar", "Cancelar"):
            assert rotulo in contenido, rotulo
        categorias = [etiqueta for _, etiqueta in form.fields["categoria"].choices]
        assert categorias == ["---", "Todas", "Fijaciones", "Herramientas"]
        marcas = [etiqueta for _, etiqueta in form.fields["marca"].choices]
        assert marcas == ["---", "Todas", "Bahco", "Tramontina"]

    def test_sin_el_permiso(self, client, martin, catalogo, django_capture_on_commit_callbacks):
        """[CP-2249]"""
        client.force_login(martin)
        antes = todos_los_precios()

        # Paso 1: sin el botón.
        assert (
            "Modificar precio en masa" not in client.get(reverse(URL_INVENTARIO)).content.decode()
        )

        # Paso 2: ningún paso.
        respuestas = [client.get(reverse(URL_VENTANA), HTTP_HX_REQUEST="true")]
        with django_capture_on_commit_callbacks(execute=True):
            for url in (URL_ACEPTAR, URL_CANCELAR, URL_CONFIRMAR):
                respuestas.append(
                    enviar(client, url, password=CONTRASENA, categoria=catalogo["herramientas"])
                )
        for respuesta in respuestas:
            assert SIN_ACCESO in texto(respuesta).lower()
        assert todos_los_precios() == antes
        assert not LogAuditoria.objects.filter(operacion="Modificación de precio en masa").exists()
        assert not Notificacion.objects.exists()

    def test_el_boton_no_cambia_la_direccion(self, cliente, catalogo):
        """[CP-2262]"""
        pantalla = cliente.get(reverse(URL_INVENTARIO)).content.decode()

        formulario = re.search(r'<form\b[^>]*id="form-filtros".*?</form>', pantalla, re.S)
        assert formulario, "la pantalla no tiene el formulario de los filtros"
        # El formulario lleva los filtros a la dirección (hx-push-url="true"), y lo
        # que está adentro lo hereda: cada elemento que hace un pedido tiene que
        # decir que no cambia la dirección, o la recarga después de confirmar
        # abriría la ventana como página suelta.
        adentro = formulario.group(0).split(">", 1)[1]
        pedidos = re.findall(r"<[a-z]+\b[^>]*\bhx-(?:get|post)=[^>]*>", adentro)
        assert any(reverse(URL_VENTANA) in elemento for elemento in pedidos)
        for elemento in pedidos:
            assert 'hx-push-url="false"' in elemento, elemento


# ############################################################################
# 2. LOS PRODUCTOS ALCANZADOS — D-1285, D-1286
# ############################################################################


class TestLosProductosAlcanzados:
    @pytest.mark.parametrize(
        ("filtros", "cantidad"),
        [
            ({"categoria": "herramientas"}, "3 productos."),
            ({"categoria": "herramientas", "subcategoria": "manuales"}, "2 productos."),
            (
                {
                    "categoria": "herramientas",
                    "subcategoria": "manuales",
                    "subcategoria_2": "destornilladores",
                },
                "1 productos.",
            ),
            ({"categoria": "herramientas", "marca": "tramontina"}, "2 productos."),
            ({"marca": "bahco"}, "2 productos (y sus 1 fraccionados)."),
            ({"categoria": "todos"}, "5 productos (y sus 1 fraccionados)."),
            ({"categoria": "fijaciones", "marca": "todos"}, "2 productos (y sus 1 fraccionados)."),
        ],
    )
    def test_los_filtros(self, cliente, catalogo, filtros, cantidad):
        """[CP-2250]"""
        elegidos = {
            campo: valor if valor == "todos" else catalogo[valor]
            for campo, valor in filtros.items()
        }
        respuesta = enviar(cliente, URL_ACEPTAR, **elegidos)

        contenido = texto(respuesta)
        assert "¿Está seguro?" in contenido
        assert f"Se va a aumentar un 10 % el precio de compra de {cantidad}" in contenido

    @pytest.mark.parametrize(
        "filtros",
        [
            {},
            {"categoria": "herramientas", "subcategoria": "electricas", "marca": "tramontina"},
        ],
    )
    def test_ningun_producto(self, cliente, catalogo, filtros):
        """[CP-2251]"""
        antes = todos_los_precios()
        respuesta = enviar(
            cliente, URL_ACEPTAR, **{campo: catalogo[valor] for campo, valor in filtros.items()}
        )

        contenido = texto(respuesta)
        assert NINGUNO in contenido
        assert "¿Está seguro?" not in contenido
        assert respuesta.context["form"]["porcentaje"].value() == "10"
        assert todos_los_precios() == antes


# ############################################################################
# 3. EL PORCENTAJE Y LOS PRECIOS — D-1287
# ############################################################################


class TestElPorcentajeYLosPrecios:
    @pytest.mark.parametrize(
        ("ajuste", "porcentaje"),
        [
            ("aumentar", ""),
            ("aumentar", "0"),
            ("aumentar", "-5"),
            ("aumentar", "2,5"),
            ("aumentar", "diez"),
            ("disminuir", "100"),
        ],
    )
    def test_el_porcentaje_invalido(self, cliente, catalogo, ajuste, porcentaje):
        """[CP-2252]"""
        respuesta = enviar(
            cliente,
            URL_ACEPTAR,
            ajuste=ajuste,
            porcentaje=porcentaje,
            categoria=catalogo["herramientas"],
        )

        assert "porcentaje" in errores(respuesta)
        assert "¿Está seguro?" not in texto(respuesta)

    @pytest.mark.parametrize(
        ("ajuste", "porcentaje", "verbo"),
        [
            ("aumentar", "1", "aumentar"),
            ("disminuir", "1", "disminuir"),
            ("disminuir", "99", "disminuir"),
        ],
    )
    def test_el_porcentaje_valido(self, cliente, catalogo, ajuste, porcentaje, verbo):
        """[CP-2252]"""
        respuesta = enviar(
            cliente,
            URL_ACEPTAR,
            ajuste=ajuste,
            porcentaje=porcentaje,
            categoria=catalogo["herramientas"],
        )

        assert f"Se va a {verbo} un {porcentaje} % el precio de compra de 3 productos." in texto(
            respuesta
        )

    def test_aumentar_los_precios(self, cliente, catalogo, django_capture_on_commit_callbacks):
        """[CP-2253]"""
        antes = todos_los_precios()

        respuesta = aplicar(
            cliente, django_capture_on_commit_callbacks, categoria=catalogo["herramientas"]
        )

        assert respuesta["HX-Refresh"] == "true"
        assert precios("MAR001") == (Decimal("5500.00"), Decimal("12320.00"))
        assert precios("DES001") == (Decimal("1320.00"), Decimal("2956.80"))
        assert precios("TAL001") == (Decimal("49500.00"), Decimal("110880.00"))
        for codigo in ("LLA001", "PIN001", "TOR001", "TOR001F", "CLV001"):
            assert todos_los_precios()[codigo] == antes[codigo], codigo
        pantalla = texto(cliente.get(reverse(URL_INVENTARIO)))
        assert EXITO.format(3) in pantalla

        # Paso 2: el redondeo sube la mitad (833,33 × 1,05 = 874,9965).
        aplicar(
            cliente,
            django_capture_on_commit_callbacks,
            porcentaje="5",
            categoria=catalogo["fijaciones"],
        )
        assert precios("CLV001") == (Decimal("875.00"), Decimal("1960.00"))
        assert precios("TOR001") == (Decimal("1050.00"), Decimal("2352.00"))
        assert venta_de("TOR001F") == Decimal("23.52")

    def test_disminuir_los_precios(self, cliente, catalogo, django_capture_on_commit_callbacks):
        """[CP-2254]"""
        antes = todos_los_precios()

        aplicar(
            cliente,
            django_capture_on_commit_callbacks,
            ajuste="disminuir",
            porcentaje="15",
            categoria=catalogo["fijaciones"],
        )

        assert precios("TOR001") == (Decimal("850.00"), Decimal("1904.00"))
        assert venta_de("TOR001F") == Decimal("19.04")
        assert precios("CLV001") == (Decimal("708.33"), Decimal("1586.66"))
        for codigo in ("MAR001", "DES001", "TAL001"):
            assert todos_los_precios()[codigo] == antes[codigo], codigo

        # El log y la notificación dicen que fue una disminución.
        [log] = LogAuditoria.objects.filter(operacion="Modificación de precio en masa")
        assert (log.instancia_posterior["ajuste"], log.instancia_posterior["porcentaje"]) == (
            "Disminución",
            15,
        )
        [notificacion] = Notificacion.objects.all()
        assert notificacion.mensaje == (
            "Modificación de precio en masa: disminución del 15 % en el precio de compra de "
            "2 productos (Gabriela Gómez)."
        )

    @pytest.mark.parametrize(
        ("porcentaje", "nombrado"),
        [
            ("300000", "TAL001"),
            ("1" + "0" * 30, "MAR001"),  # ni se puede calcular: el primero en el orden de la clave
        ],
    )
    def test_un_precio_que_superaria_el_maximo(
        self, cliente, catalogo, django_capture_on_commit_callbacks, porcentaje, nombrado
    ):
        """[CP-2255]"""
        antes = todos_los_precios()
        entradas = HistorialProducto.objects.count()

        respuesta = aplicar(
            cliente,
            django_capture_on_commit_callbacks,
            porcentaje=porcentaje,
            categoria=catalogo["herramientas"],
        )

        assert any(nombrado in error for error in respuesta.context["form"].non_field_errors())
        assert todos_los_precios() == antes
        assert HistorialProducto.objects.count() == entradas
        assert not LogAuditoria.objects.filter(operacion="Modificación de precio en masa").exists()
        assert not Notificacion.objects.exists()


# ############################################################################
# 4. LA CONFIRMACIÓN — D-1288, D-1289
# ############################################################################


class TestLaConfirmacion:
    def test_cancelar_y_la_contrasena(self, cliente, catalogo):
        """[CP-2256]"""
        antes = todos_los_precios()
        elegidos = {
            "ajuste": "disminuir",
            "porcentaje": "20",
            "categoria": catalogo["herramientas"],
            "subcategoria": catalogo["manuales"],
            "marca": catalogo["tramontina"],
        }

        # Paso 1: la confirmación, con la contraseña.
        confirmacion = enviar(cliente, URL_ACEPTAR, **elegidos)
        assert (
            "¿Está seguro? Se va a disminuir un 20 % el precio de compra de 2 productos."
            in texto(confirmacion)
        )
        assert 'name="password"' in confirmacion.content.decode()

        # Paso 2: "Cancelar" vuelve con lo cargado.
        ventana = enviar(cliente, URL_CANCELAR, **elegidos)
        form = ventana.context["form"]
        assert (form["ajuste"].value(), form["porcentaje"].value()) == ("disminuir", "20")
        assert [str(form[c].value()) for c in ("categoria", "subcategoria", "marca")] == [
            str(catalogo["herramientas"]),
            str(catalogo["manuales"]),
            str(catalogo["tramontina"]),
        ]
        assert todos_los_precios() == antes

        # Paso 3: la contraseña incorrecta.
        otra = enviar(cliente, URL_CONFIRMAR, password="otra", **elegidos)
        assert "HX-Refresh" not in otra.headers
        assert "password" in errores(otra)  # como en la fórmula: la confirmación la vuelve a pedir
        assert "¿Está seguro?" in texto(otra)
        assert todos_los_precios() == antes

    def test_una_falla_inesperada(
        self, cliente, catalogo, gerente, django_capture_on_commit_callbacks
    ):
        """[CP-2257]"""
        antes = todos_los_precios()
        entradas = HistorialProducto.objects.count()
        guardar = ProductoEmpaquetado.save

        def falla(producto, *args, **kwargs):
            if producto.cod_producto == "TAL001":
                raise DatabaseError("la base de datos no responde")
            return guardar(producto, *args, **kwargs)

        with patch.object(ProductoEmpaquetado, "save", falla):
            respuesta = aplicar(
                cliente, django_capture_on_commit_callbacks, categoria=catalogo["herramientas"]
            )

        assert respuesta["HX-Refresh"] == "true"
        assert FALLA in texto(cliente.get(reverse(URL_INVENTARIO)))
        assert todos_los_precios() == antes
        assert HistorialProducto.objects.count() == entradas
        assert not LogAuditoria.objects.filter(operacion="Modificación de precio en masa").exists()
        [notificacion] = Notificacion.objects.all()
        assert notificacion.exito is False
        assert notificacion.operacion == "Modificación de precio en masa"
        assert UsuarioNotificacion.objects.filter(
            notificacion=notificacion, usuario=gerente, canal="Personal"
        ).exists()


# ############################################################################
# 5. EL HISTORIAL, EL LOG Y LA NOTIFICACIÓN — D-1290 a D-1292
# ############################################################################


class TestElHistorialElLogYLaNotificacion:
    def test_el_historial_de_los_productos(
        self, cliente, catalogo, gerente, django_capture_on_commit_callbacks
    ):
        """[CP-2258]"""
        ahora = timezone.make_aware(datetime(2026, 11, 24, 10))
        previas = {
            codigo: HistorialProducto.objects.filter(cod_producto=codigo).count()
            for codigo in todos_los_precios()
        }

        with freeze_time(ahora):
            cliente.force_login(gerente)
            aplicar(cliente, django_capture_on_commit_callbacks, marca=catalogo["bahco"])

        def ultima(codigo):
            return HistorialProducto.objects.filter(cod_producto=codigo).order_by("pk").last()

        nuevas = {
            codigo: HistorialProducto.objects.filter(cod_producto=codigo).count() - previas[codigo]
            for codigo in previas
        }
        assert {codigo for codigo, n in nuevas.items() if n} == {"TAL001", "TOR001", "TOR001F"}
        assert all(n == 1 for n in nuevas.values() if n)
        tal, tor, granel = ultima("TAL001"), ultima("TOR001"), ultima("TOR001F")
        assert (tal.precio_compra, tal.precio_venta, tal.fecha_hora) == (
            Decimal("49500.00"),
            Decimal("110880.00"),
            ahora,
        )
        assert (tor.precio_compra, tor.precio_venta) == (Decimal("1100.00"), Decimal("2464.00"))
        assert (granel.precio_venta, granel.fecha_hora) == (Decimal("24.64"), ahora)

    def test_el_log(self, cliente, catalogo, gerente, django_capture_on_commit_callbacks):
        """[CP-2259]"""
        aplicar(cliente, django_capture_on_commit_callbacks, marca=catalogo["bahco"])

        [log] = LogAuditoria.objects.filter(operacion="Modificación de precio en masa")
        assert (log.tipo_operacion, log.modulo, log.usuario) == (
            "Modificación",
            "Inventario",
            gerente,
        )
        assert log.instancia_anterior == {
            "producto": {
                "cod_producto": "TAL001",
                "nombre": "Taladro percutor 650 W",
                "precio_compra": "45000.00",
                "precio_venta": "100800.00",
            },
            "producto 2": {
                "cod_producto": "TOR001",
                "nombre": "Caja de tornillos 6x40",
                "precio_compra": "1000.00",
                "precio_venta": "2240.00",
            },
            "fraccionado": {
                "cod_producto": "TOR001F",
                "nombre": "Caja de tornillos 6x40 - a granel",
                "precio_venta": "22.40",
            },
        }
        assert log.instancia_posterior == {
            "producto": {
                "cod_producto": "TAL001",
                "nombre": "Taladro percutor 650 W",
                "precio_compra": "49500.00",
                "precio_venta": "110880.00",
            },
            "producto 2": {
                "cod_producto": "TOR001",
                "nombre": "Caja de tornillos 6x40",
                "precio_compra": "1100.00",
                "precio_venta": "2464.00",
            },
            "fraccionado": {
                "cod_producto": "TOR001F",
                "nombre": "Caja de tornillos 6x40 - a granel",
                "precio_venta": "24.64",
            },
            "ajuste": "Aumento",
            "porcentaje": 10,
        }
        # La ventana del log se arma (D-1282).
        titulos = [instancia["nombre"] for instancia in instancias_del_log(log)]
        assert titulos == ["Producto", "Producto 2", "Fraccionado", "Datos de la operación"]

    def test_la_notificacion(self, cliente, catalogo, django_capture_on_commit_callbacks):
        """[CP-2260]"""
        aplicar(cliente, django_capture_on_commit_callbacks, categoria=catalogo["herramientas"])

        [notificacion] = Notificacion.objects.all()
        assert notificacion.mensaje == (
            "Modificación de precio en masa: aumento del 10 % en el precio de compra de "
            "3 productos (Gabriela Gómez)."
        )
        assert sorted(
            (d.usuario.correo_usuario, d.canal)
            for d in UsuarioNotificacion.objects.filter(notificacion=notificacion)
        ) == [
            ("gerente@gama.com", "Gestión"),
            ("gerente@gama.com", "Personal"),
            ("martin@gama.com", "Personal"),
        ]


# ############################################################################
# 6. EL RECORRIDO COMPLETO — D-1283 a D-1292
# ############################################################################


class TestElRecorrido:
    def test_recorrido_completo(self, cliente, catalogo, django_capture_on_commit_callbacks):
        """[CP-2261]"""
        elegidos = {"categoria": catalogo["herramientas"], "marca": catalogo["tramontina"]}

        # 1. La pantalla y el botón.
        assert reverse(URL_VENTANA) in cliente.get(reverse(URL_INVENTARIO)).content.decode()
        assert cliente.get(reverse(URL_VENTANA), HTTP_HX_REQUEST="true").status_code == 200

        # 2. Aceptar: la confirmación con 2 productos.
        confirmacion = texto(enviar(cliente, URL_ACEPTAR, **elegidos))
        assert "Se va a aumentar un 10 % el precio de compra de 2 productos." in confirmacion

        # 3. Confirmar: los precios, el historial, el log y la notificación.
        aplicar(cliente, django_capture_on_commit_callbacks, **elegidos)
        assert precios("MAR001") == (Decimal("5500.00"), Decimal("12320.00"))
        assert precios("DES001") == (Decimal("1320.00"), Decimal("2956.80"))
        assert HistorialProducto.objects.filter(
            cod_producto="MAR001", precio_compra=Decimal("5500.00")
        ).exists()
        assert LogAuditoria.objects.filter(operacion="Modificación de precio en masa").exists()
        assert Notificacion.objects.filter(operacion="Modificación de precio en masa").exists()

        # 4. La pantalla de inventario, con el mensaje y los precios nuevos.
        pantalla = texto(cliente.get(reverse(URL_INVENTARIO)))
        assert EXITO.format(2) in pantalla
        assert "12.320,00" in pantalla
