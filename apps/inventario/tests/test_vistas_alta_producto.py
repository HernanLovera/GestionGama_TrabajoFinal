"""
Pruebas de la pantalla de alta de producto empaquetado (CU-01) y del alta automática
de su fraccionado (CU-04) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-01, CU-04, el DSS de CU-01, los contratos CO-01 y CO-02, sus DSD,
RF-01, RF-02, RF-06, RF-20, RF-21, RNF-10 y las decisiones del autor D-58, D-104
y D-105 a D-109. El pedido del descuento por expiración al dar de alta un producto
expirable, y antes la carga de sus lotes si tiene stock (sección 11.1): CU-90, CU-91,
CU-119, DEP-07a, D-216 a D-218, D-740 y D-741.

Del código existente se toman solo los nombres de las URL (agregar_producto,
confirmar_agregar, volver_agregar, aplicar_agregar) y el dato "form" que la
pantalla entrega a la plantilla (D-89). Los nombres de los campos son los del
modelo; el código del fraccionado se llama cod_fraccionable, como en CO-02.

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"      la confirmación del alta (D-106)
  "éxito"            el alta se realizó (CU-01 paso 8)
  "no tiene acceso"  falta el permiso de alta (D-105)
  "no se pudo"       falla inesperada (D-107)
  "no se pudo solicitar el descuento"
                     falla del módulo de descuentos después del alta (D-217)
El nombre del producto aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos (DEP-08): para un usuario sin el permiso de alta se quita ese permiso
    de la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - descuentos (DEP-07a, D-216): solicitar_descuento_expiracion, en la pantalla;
    devuelve la dirección de la ventana del alta del descuento, o None;
  - el pedido de la carga de los lotes (D-741): solo para simular que falla;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

import html
import re
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    Producto,
    ProductoEmpaquetado,
    ProductoFraccionado,
    Tamano,
)
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_FORMULARIO = "inventario:agregar_producto"
URL_AGREGAR = "inventario:confirmar_agregar"  # "Agregar": pide la confirmación
URL_CANCELAR = "inventario:volver_agregar"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "inventario:aplicar_agregar"  # "Confirmar": registra
URL_INVENTARIO = "inventario:inventario"
DESCUENTO_EXPIRACION = "apps.inventario.views.productos.solicitar_descuento_expiracion"  # DEP-07a
VENTANA_DEL_DESCUENTO = "/descuentos/simulada/"  # la dirección que devuelve el simulador
CARGA_DE_LOTES = "apps.inventario.views.productos.solicitar_carga_de_lotes"  # D-741
URL_CARGA_DE_LOTES = "inventario:cargar_lotes"  # la carga automática de los lotes


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def enviar(cliente, url, datos):
    """Envía el formulario desde la pantalla (pedido de HTMX, sin recargar)."""
    return cliente.post(reverse(url), datos, HTTP_HX_REQUEST="true")


def formulario(datos_paquete, **cambios):
    """
    Datos del formulario de alta, como los envía el navegador: las clasificaciones
    por su id, los números como texto, un dato vacío como "" y las casillas
    marcadas como "on" (las desmarcadas no se envían).
    """
    enviados = {}
    for campo, valor in dict(datos_paquete, **cambios).items():
        if isinstance(valor, bool):
            if valor:
                enviados[campo] = "on"
        elif valor is None:
            enviados[campo] = ""
        elif hasattr(valor, "pk"):
            enviados[campo] = valor.pk
        else:
            enviados[campo] = str(valor)
    return enviados


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de alta (D-105)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-01)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_alta(usuario):
    """El empleado conserva el permiso de ver el inventario, pero no el de alta (DEP-08)."""
    usuario.roles.set([rol_sin_permiso("inventario.alta_producto")])


@pytest.fixture
def anuncios():
    """Oyente de prueba en lugar del módulo de notificaciones (RNF-10, D-79)."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


# ############################################################################
# 11. ALTA DE PRODUCTO EMPAQUETADO (PANTALLA) — CU-01, CU-04, CO-01, CO-02,
#     D-58, D-104 a D-109
# ############################################################################


class TestAccesoAltaProducto:
    @pytest.mark.parametrize(
        "url, metodo",
        [
            (URL_FORMULARIO, "get"),
            (URL_AGREGAR, "post"),
            (URL_CANCELAR, "post"),
            (URL_CONFIRMAR, "post"),
        ],
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db, url, metodo):
        """[CP-181]"""
        respuesta = getattr(client, metodo)(reverse(url))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_alta_segun_el_permiso(self, request, cliente, formula, con_permiso):
        """[CP-183]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_alta")

        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        assert (reverse(URL_FORMULARIO) in contenido) is con_permiso

    def test_sin_el_permiso_de_alta(self, cliente, datos_paquete, sin_permiso_de_alta, anuncios):
        """[CP-184]"""
        datos = formulario(datos_paquete)

        respuestas = [
            cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true"),
            enviar(cliente, URL_AGREGAR, datos),
            enviar(cliente, URL_CANCELAR, datos),
            enviar(cliente, URL_CONFIRMAR, datos),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []


class TestAltaProducto:
    def test_el_formulario_ofrece_las_clasificaciones_activas(
        self, cliente, categoria, marca, modelo, tamano
    ):
        """[CP-185]"""
        subcategoria = Categoria.objects.create(nombre="Tornillos", padre=categoria)
        de_baja = [
            Categoria.objects.create(nombre="Viejas"),
            Marca.objects.create(nombre="Vieja"),
            Modelo.objects.create(nombre="Z900"),
            Tamano.objects.create(nombre="Gigante"),
        ]
        for objeto in de_baja:
            type(objeto).objects.filter(pk=objeto.pk).update(baja=True)

        campos = cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true").context["form"].fields

        assert set(campos["categoria"].queryset) == {categoria, subcategoria}
        assert set(campos["marca"].queryset) == {marca}
        assert set(campos["modelo"].queryset) == {modelo}
        assert set(campos["tamano"].queryset) == {tamano}
        assert {valor for valor, _ in campos["tipo_medicion"].choices if valor} == {
            "Unidades",
            "Peso",
        }
        assert "cod_fraccionable" in campos

    def test_agregar_pide_confirmacion_sin_registrar(self, cliente, datos_paquete, anuncios):
        """[CP-186]"""
        contenido = pagina(enviar(cliente, URL_AGREGAR, formulario(datos_paquete)))

        assert "está seguro" in contenido
        assert "&quot;caja de tornillos 6x40&quot;" in contenido
        assert not Producto.objects.exists()
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_los_datos(self, cliente, datos_paquete, anuncios):
        """[CP-187]"""
        datos = formulario(datos_paquete, es_fraccionable=True, cod_fraccionable="TOR001F")

        respuesta = enviar(cliente, URL_CANCELAR, datos)

        form = respuesta.context["form"]
        assert form["nombre"].value() == "Caja de tornillos 6x40"
        assert form["cod_producto"].value() == "TOR001"
        assert str(form["marca"].value()) == str(datos_paquete["marca"].pk)
        assert form["cod_fraccionable"].value() == "TOR001F"
        assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []

    def test_confirmar_registra_el_producto(self, cliente, usuario, datos_paquete, anuncios):
        """[CP-188]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete))

        # La pantalla del inventario se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert paquete.marca == datos_paquete["marca"]
        assert str(paquete.precio_venta) == "2240.00"  # 1000 × 2,24
        assert not ProductoFraccionado.objects.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de producto",
                "detalle": "Caja de tornillos 6x40",
                "exito": True,
                "error": None,
            }
        ]
        # Al recargarse, el mensaje aparece arriba de la lista de productos.
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        mensaje = "producto &quot;caja de tornillos 6x40&quot; registrado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    def test_confirmar_un_fraccionable_registra_los_dos_productos(
        self, cliente, usuario, datos_paquete, anuncios
    ):
        """[CP-189]"""
        datos = formulario(datos_paquete, es_fraccionable=True, cod_fraccionable="TOR001F")

        enviar(cliente, URL_CONFIRMAR, datos)

        fraccionado = ProductoFraccionado.objects.get(cod_producto="TOR001F")
        assert fraccionado.producto_origen.cod_producto == "TOR001"
        assert fraccionado.nombre == "Caja de tornillos 6x40 - a granel"
        # Una sola notificación, que nombra a los dos productos.
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de producto",
                "detalle": "Caja de tornillos 6x40 y Caja de tornillos 6x40 - a granel",
                "exito": True,
                "error": None,
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert (
            "productos &quot;caja de tornillos 6x40&quot; y "
            "&quot;caja de tornillos 6x40 - a granel&quot; registrados con éxito"
        ) in contenido

    def test_los_datos_opcionales_pueden_quedar_vacios(self, cliente, datos_paquete):
        """[CP-190]"""
        datos = formulario(
            datos_paquete,
            precio_compra=None,
            cant_stock=None,
            umbral_minimo=None,
            cant_reposicion=None,
        )

        enviar(cliente, URL_CONFIRMAR, datos)

        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        assert paquete.precio_compra == 0 and paquete.precio_venta == 0
        assert paquete.cant_stock == 0

    def test_los_codigos_se_convierten_a_mayusculas(self, cliente, datos_paquete):
        """[CP-191]"""
        datos = formulario(
            datos_paquete,
            cod_producto="tor001",
            es_fraccionable=True,
            cod_fraccionable="tor001f",
        )

        enviar(cliente, URL_CONFIRMAR, datos)

        assert ProductoEmpaquetado.objects.filter(cod_producto="TOR001").exists()
        assert ProductoFraccionado.objects.filter(cod_producto="TOR001F").exists()

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"nombre": None}, "nombre"),
            ({"cod_producto": None}, "cod_producto"),
            ({"cod_producto": "TOR 001"}, "cod_producto"),
            ({"marca": None}, "marca"),
            ({"tipo_medicion": None}, "tipo_medicion"),
            ({"cant_paquete": "0"}, "cant_paquete"),
            ({"precio_compra": "-1"}, "precio_compra"),
            ({"umbral_minimo": "2.5"}, "umbral_minimo"),
            ({"es_fraccionable": True, "cod_fraccionable": None}, "cod_fraccionable"),
            ({"es_fraccionable": True, "cod_fraccionable": "TOR001"}, "cod_fraccionable"),
            ({"cod_fraccionable": "TOR001F"}, "cod_fraccionable"),  # no es fraccionable
            ({"cant_paquete": "2.5"}, "cant_paquete"),  # se mide por unidades
            ({"precio_compra": "5000000000"}, "precio_compra"),  # venta: 11.200.000.000
            ({"cant_reposicion": "0"}, "cant_reposicion"),
            ({"cant_stock": "-1"}, "cant_stock"),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, datos_paquete, anuncios, cambios, campo
    ):
        """[CP-192]"""
        respuesta = enviar(cliente, URL_AGREGAR, formulario(datos_paquete, **cambios))

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize("largo, valido", [(89, True), (90, False)])
    def test_largo_del_nombre(self, cliente, datos_paquete, largo, valido):
        """[CP-193]"""
        respuesta = enviar(cliente, URL_AGREGAR, formulario(datos_paquete, nombre="x" * largo))

        assert ("está seguro" in pagina(respuesta)) is valido
        if not valido:  # la confirmación no trae el formulario
            assert "nombre" in errores(respuesta)

    @pytest.mark.parametrize(
        "producto, codigo, nombre",
        [
            ("paquete", "TOR001", "caja de tornillos 6x40"),
            ("paquete_fraccionable", "CLV001F", "caja de clavos 2 pulgadas - a granel"),
        ],
    )
    def test_codigo_repetido_informa_el_producto_que_lo_tiene(
        self, request, cliente, datos_paquete, anuncios, producto, codigo, nombre
    ):
        """[CP-194]"""
        request.getfixturevalue(producto)
        datos = formulario(datos_paquete, cod_producto=codigo, nombre="Otro producto")

        respuesta = enviar(cliente, URL_AGREGAR, datos)

        error = " ".join(errores(respuesta)["cod_producto"]).lower()
        assert nombre in error and "b640" in error  # nombre y modelo
        assert not Producto.objects.filter(nombre="Otro producto").exists()
        assert anuncios == []

    def test_codigo_del_fraccionado_repetido(self, cliente, paquete, datos_paquete, anuncios):
        """[CP-195]"""
        datos = formulario(
            datos_paquete,
            cod_producto="CLV002",
            es_fraccionable=True,
            cod_fraccionable="TOR001",
        )

        respuesta = enviar(cliente, URL_AGREGAR, datos)

        assert "cod_fraccionable" in errores(respuesta)
        assert not Producto.objects.filter(cod_producto="CLV002").exists()
        assert anuncios == []

    def test_al_confirmar_los_datos_ya_no_son_validos(self, cliente, datos_paquete, anuncios):
        """[CP-196]"""
        datos = formulario(datos_paquete)
        enviar(cliente, URL_AGREGAR, datos)
        ProductoEmpaquetado.crear(**dict(datos_paquete, nombre="Registrado mientras tanto"))

        respuesta = enviar(cliente, URL_CONFIRMAR, datos)

        assert "HX-Refresh" not in respuesta.headers
        assert "cod_producto" in errores(respuesta)
        assert Producto.objects.filter(cod_producto="TOR001").count() == 1
        assert anuncios == []

    def test_falla_inesperada_al_registrar(self, cliente, usuario, datos_paquete, anuncios):
        """[CP-197]"""
        with patch.object(
            ProductoEmpaquetado, "save", side_effect=DatabaseError("conexión perdida")
        ):
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete))

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert not Producto.objects.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de producto",
                "detalle": "Caja de tornillos 6x40",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-productos"')


# ############################################################################
# 11.1 LOTES Y DESCUENTO POR EXPIRACIÓN EN EL ALTA — CU-90, CU-91, CU-119; DEP-07a;
#      D-216 a D-218, D-740 y D-741
# ############################################################################


def cargar_los_lotes(cliente, producto):
    """
    En la carga automática del producto, carga todas sus unidades en un lote que
    vence en 60 días y confirma, como lo haría el usuario. Devuelve la respuesta
    de "Confirmar".
    """
    producto.refresh_from_db()
    cliente.get(reverse(URL_CARGA_DE_LOTES, args=[producto.pk]), HTTP_HX_REQUEST="true")
    cliente.post(
        reverse("inventario:agregar_lote", args=[producto.pk]),
        {
            "cantidad": str(producto.cant_stock.normalize()),
            "fecha": (timezone.localdate() + timedelta(days=60)).isoformat(),
        },
        HTTP_HX_REQUEST="true",
    )
    return cliente.post(
        reverse("inventario:aplicar_lotes", args=[producto.pk]), HTTP_HX_REQUEST="true"
    )


def lleva_a_la_carga(respuesta, producto):
    """La respuesta lleva a la carga automática de los lotes del producto, sin recargar."""
    return (
        respuesta.status_code == 302
        and respuesta.url == reverse(URL_CARGA_DE_LOTES, args=[producto.pk])
        and "HX-Refresh" not in respuesta.headers
    )


def inventario(cliente):
    """La pantalla del inventario (la recarga), donde aparecen los mensajes."""
    return pagina(cliente.get(reverse(URL_INVENTARIO)))


class TestLotesYDescuentoEnElAlta:
    @pytest.mark.parametrize("fraccionable", [False, True], ids=["empaquetado", "fraccionable"])
    def test_con_stock_primero_los_lotes_despues_el_descuento(
        self, cliente, usuario, datos_paquete, anuncios, fraccionable
    ):
        """[CP-100]"""
        fraccion = {"es_fraccionable": True, "cod_fraccionable": "TOR001F"} if fraccionable else {}
        datos = formulario(datos_paquete, es_expirable=True, **fraccion)

        with patch(DESCUENTO_EXPIRACION, return_value=VENTANA_DEL_DESCUENTO) as solicitar:
            respuesta = enviar(cliente, URL_CONFIRMAR, datos)

        # El producto queda registrado antes de pedir los lotes y el descuento.
        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        assert paquete.es_expirable is True
        if fraccionable:
            assert ProductoFraccionado.objects.get(cod_producto="TOR001F").es_expirable is True
        assert [anuncio["exito"] for anuncio in anuncios] == [True]
        # Se pide el descuento una sola vez, por el paquete: el del fraccionado lo
        # pide descuentos a continuación.
        solicitar.assert_called_once_with(usuario, paquete)
        # Primero, la carga automática de los lotes del paquete (40 unidades).
        assert lleva_a_la_carga(respuesta, paquete)
        ventana = cliente.get(respuesta.url, HTTP_HX_REQUEST="true")
        assert "cargue las 40 unidades restantes para continuar" in pagina(ventana)

        # Confirmados los lotes, sigue la ventana del descuento.
        confirmada = cargar_los_lotes(cliente, paquete)
        assert paquete.lotes.count() == 1
        assert confirmada.status_code == 302
        assert confirmada.url == VENTANA_DEL_DESCUENTO
        assert "HX-Refresh" not in confirmada.headers

        contenido = inventario(cliente)
        assert "registrado" in contenido
        assert "cargados con éxito" in contenido

    @pytest.mark.parametrize("situacion", ["no_expirable", "sin_permiso", "alta_fallida"])
    def test_cuando_no_se_pide_el_descuento(self, cliente, datos_paquete, situacion):
        """[CP-101]"""
        if situacion == "no_expirable":
            datos = formulario(datos_paquete)
        else:
            # Sin stock: no hay lotes que cargar (con stock, CP-1334).
            datos = formulario(datos_paquete, es_expirable=True, cant_stock=0)
        respuesta_de_descuentos = None if situacion == "sin_permiso" else VENTANA_DEL_DESCUENTO

        with patch(DESCUENTO_EXPIRACION, return_value=respuesta_de_descuentos) as solicitar:
            if situacion == "alta_fallida":
                with patch.object(
                    ProductoEmpaquetado, "save", side_effect=DatabaseError("conexión perdida")
                ):
                    respuesta = enviar(cliente, URL_CONFIRMAR, datos)
            else:
                respuesta = enviar(cliente, URL_CONFIRMAR, datos)

        # La pantalla del inventario se recarga, como en cualquier alta.
        assert respuesta.headers.get("HX-Refresh") == "true"
        contenido = inventario(cliente)
        if situacion == "no_expirable":
            solicitar.assert_not_called()
        elif situacion == "sin_permiso":
            # Descuentos responde que no hay ventana para este usuario.
            solicitar.assert_called_once()
        else:
            # Si el producto no quedó registrado, no se pide su descuento.
            solicitar.assert_not_called()
        if situacion == "alta_fallida":
            assert not Producto.objects.exists()
            assert "no se pudo" in contenido
        else:
            assert ProductoEmpaquetado.objects.filter(cod_producto="TOR001").exists()
            assert "registrado con éxito" in contenido
            assert "no se pudo" not in contenido

    def test_falla_del_modulo_de_descuentos_despues_del_alta(
        self, cliente, usuario, datos_paquete, anuncios
    ):
        """[CP-102]"""
        datos = formulario(
            datos_paquete, es_expirable=True, es_fraccionable=True, cod_fraccionable="TOR001F"
        )

        with patch(DESCUENTO_EXPIRACION, side_effect=RuntimeError("Falla del módulo")):
            respuesta = enviar(cliente, URL_CONFIRMAR, datos)

        # El alta no se deshace: se admite un expirable sin descuento (D-217).
        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        assert ProductoFraccionado.objects.filter(cod_producto="TOR001F").exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de producto",
                "detalle": "Caja de tornillos 6x40 y Caja de tornillos 6x40 - a granel",
                "exito": True,
                "error": None,
            }
        ]
        # Los lotes se cargan igual: tiene stock.
        assert lleva_a_la_carga(respuesta, paquete)
        assert cargar_los_lotes(cliente, paquete).headers.get("HX-Refresh") == "true"

        contenido = inventario(cliente)
        assert "registrados con éxito" in contenido
        assert "cargados con éxito" in contenido
        assert (
            "no se pudo solicitar el descuento por expiración de "
            "&quot;caja de tornillos 6x40&quot;"
        ) in contenido
        assert "puede crearlo desde la pantalla de descuentos" in contenido

    def test_alta_de_un_expirable_con_stock_de_punta_a_punta(self, cliente, datos_paquete):
        """[CP-111]"""
        # Paso 1: el alta lleva a la carga real de los lotes, y la carga a la ventana
        # real del descuento.
        respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete, es_expirable=True))
        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        assert lleva_a_la_carga(respuesta, paquete)
        confirmada = cargar_los_lotes(cliente, paquete)
        ventana = reverse("descuentos:alta_automatica_expiracion", args=[paquete.pk])
        assert confirmada.status_code == 302 and confirmada.url == ventana
        # La ventana pide el nombre, el porcentaje y los días de anticipación (CU-90 paso 2).
        assert set(cliente.get(ventana, HTTP_HX_REQUEST="true").context["form"].fields) == {
            "nombre_desc",
            "porcentaje_desc",
            "dias_anticipacion",
        }

        # Paso 2: creado el descuento, se recarga con todos los mensajes juntos.
        creado = cliente.post(
            reverse("descuentos:aplicar_alta_automatica_expiracion", args=[paquete.pk]),
            {
                "nombre_desc": "Vencimiento tornillos",
                "porcentaje_desc": "25",
                "dias_anticipacion": "10",
            },
            HTTP_HX_REQUEST="true",
        )
        assert creado.headers.get("HX-Refresh") == "true"
        assert paquete.lotes.count() == 1
        assert DescPorExpiracion.objects.filter(producto=paquete, baja=False).exists()
        contenido = inventario(cliente)
        assert "registrado con éxito" in contenido
        assert "cargados con éxito" in contenido
        assert "&quot;vencimiento tornillos&quot; creado con éxito" in contenido

        # Paso 3: un fraccionable sigue, después de su descuento, con el del fraccionado.
        datos = formulario(
            datos_paquete,
            nombre="Caja de tornillos 8x50",
            cod_producto="TOR002",
            es_expirable=True,
            es_fraccionable=True,
            cod_fraccionable="TOR002F",
        )
        enviar(cliente, URL_CONFIRMAR, datos)
        otro = ProductoEmpaquetado.objects.get(cod_producto="TOR002")
        assert cargar_los_lotes(cliente, otro).url == reverse(
            "descuentos:alta_automatica_expiracion", args=[otro.pk]
        )
        creado = cliente.post(
            reverse("descuentos:aplicar_alta_automatica_expiracion", args=[otro.pk]),
            {
                "nombre_desc": "Vencimiento tornillos 8x50",
                "porcentaje_desc": "25",
                "dias_anticipacion": "10",
            },
            HTTP_HX_REQUEST="true",
        )
        fraccionado = otro.producto_fraccionado
        assert creado.status_code == 302
        assert creado.url == reverse("descuentos:alta_automatica_expiracion", args=[fraccionado.pk])
        cancelado = cliente.post(
            reverse("descuentos:cancelar_alta_automatica_expiracion", args=[fraccionado.pk]),
            HTTP_HX_REQUEST="true",
        )
        assert cancelado.headers.get("HX-Refresh") == "true"
        contenido = inventario(cliente)
        assert "registrados con éxito" in contenido
        assert "cargados con éxito" in contenido
        assert "&quot;vencimiento tornillos 8x50&quot; creado con éxito" in contenido
        assert (
            "no se creó el descuento por expiración de &quot;caja de tornillos 8x50 - a granel&quot;"
            in contenido
        )

    def test_sin_el_permiso_de_cargar_lotes_directo_al_descuento(
        self, cliente, usuario, datos_paquete
    ):
        """[CP-1333]"""
        usuario.roles.set([rol_sin_permiso("inventario.cargar_lotes")])

        with patch(DESCUENTO_EXPIRACION, return_value=VENTANA_DEL_DESCUENTO) as solicitar:
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete, es_expirable=True))

        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        solicitar.assert_called_once_with(usuario, paquete)
        assert respuesta.status_code == 302
        assert respuesta.url == VENTANA_DEL_DESCUENTO
        assert not paquete.lotes.exists()
        contenido = inventario(cliente)
        assert "registrado con éxito" in contenido
        # El producto queda con el aviso de las unidades por cargar.
        assert 'data-tooltip="faltan cargar 40 unidades"' in contenido

    def test_sin_la_ventana_del_descuento_los_lotes_y_la_recarga(self, cliente, datos_paquete):
        """[CP-1334]"""
        with patch(DESCUENTO_EXPIRACION, return_value=None) as solicitar:
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete, es_expirable=True))

        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        solicitar.assert_called_once()
        assert lleva_a_la_carga(respuesta, paquete)
        assert cargar_los_lotes(cliente, paquete).headers.get("HX-Refresh") == "true"
        assert paquete.lotes.count() == 1
        contenido = inventario(cliente)
        assert "registrado con éxito" in contenido
        assert "cargados con éxito" in contenido

    def test_falla_el_pedido_de_la_carga(self, cliente, usuario, datos_paquete, anuncios):
        """[CP-1335]"""
        with (
            patch(DESCUENTO_EXPIRACION, return_value=VENTANA_DEL_DESCUENTO),
            patch(CARGA_DE_LOTES, side_effect=RuntimeError("Falla al pedir la carga")),
        ):
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete, es_expirable=True))

        # El alta no se deshace y se sigue al descuento.
        assert ProductoEmpaquetado.objects.filter(cod_producto="TOR001").exists()
        assert [anuncio["exito"] for anuncio in anuncios] == [True]
        assert respuesta.status_code == 302
        assert respuesta.url == VENTANA_DEL_DESCUENTO
        contenido = inventario(cliente)
        assert "registrado con éxito" in contenido
        assert (
            "no se pudo solicitar la carga de lotes de &quot;caja de tornillos 6x40&quot;. "
            "puede cargarlos desde la pantalla de inventario."
        ) in contenido

    def test_sin_stock_directo_al_descuento(self, cliente, usuario, datos_paquete):
        """[CP-1336]"""
        datos = formulario(datos_paquete, es_expirable=True, cant_stock=0)

        with patch(DESCUENTO_EXPIRACION, return_value=VENTANA_DEL_DESCUENTO) as solicitar:
            respuesta = enviar(cliente, URL_CONFIRMAR, datos)

        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        solicitar.assert_called_once_with(usuario, paquete)
        assert not paquete.lotes.exists()
        assert respuesta.status_code == 302
        assert respuesta.url == VENTANA_DEL_DESCUENTO


# ############################################################################
# 23. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-418, D-420, D-421
# ############################################################################


def ocultos(respuesta):
    """
    Los datos que la confirmación reenvía ocultos hasta "Confirmar", leídos del
    HTML, como {nombre: [valores]} (sin el token de seguridad).
    """
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)">', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(html.unescape(valor))
    return encontrados


class TestDatosControladosAlta:
    def test_cancelar_con_los_datos_validados(self, cliente, datos_paquete, anuncios):
        """[CP-817] paso 1"""
        datos = formulario(
            datos_paquete,
            nombre="  Caja de tornillos 6x40  ",
            cod_producto="tor001",
            cant_stock="040",
        )

        respuesta = enviar(cliente, URL_CANCELAR, datos)

        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre"].value() == "Caja de tornillos 6x40"
        assert form["cod_producto"].value() == "TOR001"
        assert str(form["cant_stock"].value()) == "40"
        assert str(form["marca"].value()) == str(datos_paquete["marca"].pk)
        assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize(
        "campo, valor",
        [("precio_compra", "abc"), ("marca", 999999), ("cod_producto", "TOR-001")],
    )
    def test_cancelar_con_datos_alterados(self, cliente, datos_paquete, anuncios, campo, valor):
        """[CP-817] paso 2"""
        respuesta = enviar(cliente, URL_CANCELAR, formulario(datos_paquete, **{campo: valor}))

        assert set(errores(respuesta)) == {campo}
        assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []

    def test_la_confirmacion_lleva_los_datos_validados(self, cliente, datos_paquete, anuncios):
        """[CP-822] paso 1"""
        datos = formulario(
            datos_paquete,
            nombre="  Caja de tornillos 6x40  ",
            cod_producto="tor001",
            cant_stock="040",
            cod_fraccionable="",
        )
        datos["baja"] = "1"  # un dato que el formulario no tiene

        respuesta = enviar(cliente, URL_AGREGAR, datos)

        assert "está seguro" in pagina(respuesta)
        assert ocultos(respuesta) == {
            "nombre": ["Caja de tornillos 6x40"],
            "cod_producto": ["TOR001"],
            "marca": [str(datos_paquete["marca"].pk)],
            "modelo": [str(datos_paquete["modelo"].pk)],
            "categoria": [str(datos_paquete["categoria"].pk)],
            "tamano": [str(datos_paquete["tamano"].pk)],
            "tipo_medicion": ["Unidades"],
            "cant_paquete": ["100"],
            "precio_compra": ["1000.00"],
            "cant_stock": ["40"],
            "umbral_minimo": ["10"],
            "cant_reposicion": ["20"],
        }
        assert not Producto.objects.exists()
        assert anuncios == []

    def test_la_confirmacion_lleva_la_casilla_marcada(self, cliente, datos_paquete, anuncios):
        """[CP-822] paso 2"""
        datos = formulario(datos_paquete, es_fraccionable=True, cod_fraccionable="tor001f")

        respuesta = enviar(cliente, URL_AGREGAR, datos)

        enviados = ocultos(respuesta)
        assert enviados["es_fraccionable"] == ["on"]
        assert enviados["cod_fraccionable"] == ["TOR001F"]
        assert "es_expirable" not in enviados
        assert not Producto.objects.exists()
        assert anuncios == []


# ############################################################################
# LOS NÚMEROS FUERA DE RANGO — D-699
# ############################################################################

PRECIO_FUERA = "El precio de compra no puede superar 99.999.999,99."
CONTENIDO_FUERA = "El contenido por paquete no puede superar 99.999.999,99."
STOCK_FUERA = "El stock no puede superar 99.999.999."
UMBRAL_FUERA = "El umbral mínimo no puede superar 2.147.483.647."
REPOSICION_FUERA = "La cantidad de reposición no puede superar 2.147.483.647."


@pytest.mark.django_db
class TestNumerosFueraDeRangoAlta:
    @pytest.mark.parametrize(
        "campo, en_el_tope, fuera, mensaje, cambios",
        [
            ("precio_compra", "99999999.99", "100000000.00", PRECIO_FUERA, {}),
            (
                "cant_paquete",
                "99999999.99",
                "100000000.00",
                CONTENIDO_FUERA,
                {"tipo_medicion": "Peso"},
            ),
            ("cant_stock", "99999999", "100000000", STOCK_FUERA, {}),
            ("umbral_minimo", "2147483647", "2147483648", UMBRAL_FUERA, {}),
            ("cant_reposicion", "2147483647", "2147483648", REPOSICION_FUERA, {}),
        ],
        ids=["precio", "contenido", "stock", "umbral", "reposicion"],
    )
    def test_el_alta_con_numeros_fuera_de_rango(
        self, cliente, datos_paquete, anuncios, campo, en_el_tope, fuera, mensaje, cambios
    ):
        """[CP-1304]"""
        en_tope = enviar(
            cliente, URL_AGREGAR, formulario(datos_paquete, **cambios, **{campo: en_el_tope})
        )
        assert "está seguro" in pagina(en_tope), campo

        for valor in (fuera, "9" * 31):
            respuesta = enviar(
                cliente, URL_AGREGAR, formulario(datos_paquete, **cambios, **{campo: valor})
            )
            assert errores(respuesta)[campo] == [mensaje], (campo, valor)
            assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []


# ############################################################################
# 27. CAJA BLANCA DEL ALTA — D-910
# ############################################################################


class TestCajaBlancaAlta:
    def test_el_modelo_rechaza_el_codigo_al_registrar(self, cliente, datos_paquete, anuncios):
        """[CP-1634]"""
        crear = ProductoEmpaquetado.crear

        def con_un_alta_en_el_medio(**datos):
            # Entre la validación del formulario y el registro, otro usuario
            # registra un producto con el mismo código.
            crear(**dict(datos_paquete, nombre="Registrado mientras tanto"))
            return crear(**datos)

        with patch.object(ProductoEmpaquetado, "crear", side_effect=con_un_alta_en_el_medio):
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete))

        assert "HX-Refresh" not in respuesta.headers
        assert "cod_producto" in errores(respuesta)
        assert list(Producto.objects.values_list("nombre", flat=True)) == [
            "Registrado mientras tanto"
        ]
        assert anuncios == []

    def test_el_precio_de_venta_superaria_el_maximo(self, cliente, datos_paquete, anuncios):
        """[CP-1635]"""
        FormulaCalculo.obtener_formula().modificar(21, 9880)  # factor 100,01

        respuesta = enviar(
            cliente, URL_AGREGAR, formulario(datos_paquete, precio_compra="99999999.99")
        )

        assert errores(respuesta)["precio_compra"] == [
            "Con ese precio de compra, el precio de venta supera el máximo permitido."
        ]
        assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []


# ############################################################################
# 29. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-01, CU-04, D-947
# ############################################################################


class TestRecorridoCompletoDelAlta:
    def test_recorrido_completo_del_alta_de_un_producto_empaquetado(
        self, cliente, usuario, datos_paquete, anuncios
    ):
        """[CP-1698]"""
        # 1. El botón de la pantalla abre el formulario, con las clasificaciones activas.
        assert reverse(URL_FORMULARIO) in pagina(cliente.get(reverse(URL_INVENTARIO)))
        campos = cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true").context["form"].fields
        for campo in (
            "cod_producto",
            "nombre",
            "marca",
            "modelo",
            "categoria",
            "tamano",
            "tipo_medicion",
            "es_fraccionable",
            "es_expirable",
            "cant_paquete",
            "cant_stock",
            "precio_compra",
            "umbral_minimo",
            "cant_reposicion",
        ):
            assert campo in campos, campo
        assert set(campos["marca"].queryset) == {datos_paquete["marca"]}

        # 2. "Agregar" pide la confirmación sin registrar nada.
        datos = formulario(datos_paquete, cod_producto="tor001")
        assert "está seguro" in pagina(enviar(cliente, URL_AGREGAR, datos))
        assert not Producto.objects.exists()

        # 3. "Confirmar" registra el producto con su precio de venta, recarga y lo anuncia.
        respuesta = enviar(cliente, URL_CONFIRMAR, datos)
        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete = ProductoEmpaquetado.objects.get()
        assert (
            paquete.cod_producto,
            paquete.nombre,
            paquete.marca,
            paquete.modelo,
            paquete.categoria,
            paquete.tamano,
            paquete.tipo_medicion,
            paquete.es_fraccionable,
            paquete.es_expirable,
            paquete.cant_paquete,
            paquete.cant_stock,
            paquete.precio_compra,
            paquete.umbral_minimo,
            paquete.cant_reposicion,
        ) == (
            "TOR001",
            "Caja de tornillos 6x40",
            datos_paquete["marca"],
            datos_paquete["modelo"],
            datos_paquete["categoria"],
            datos_paquete["tamano"],
            "Unidades",
            False,
            False,
            100,
            40,
            1000,
            10,
            20,
        )
        assert str(paquete.precio_venta) == "2240.00"
        assert paquete.estado_stock == "Stock ideal"
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (usuario, "Alta de producto", True)
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        mensaje, lista = contenido.split('id="tabla-productos"', 1)
        assert "registrado con éxito" in mensaje
        assert "tor001" in lista

    def test_recorrido_completo_del_alta_automatica_del_fraccionado(
        self, cliente, usuario, datos_paquete, anuncios
    ):
        """[CP-1699]"""
        datos = formulario(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_paquete=25,
            cant_stock=12,
            umbral_minimo=5,
        )
        assert "está seguro" in pagina(enviar(cliente, URL_AGREGAR, datos))
        enviar(cliente, URL_CONFIRMAR, datos)

        paquete = ProductoEmpaquetado.objects.get(cod_producto="CEM001")
        fraccionado = ProductoFraccionado.objects.get(cod_producto="CEM001F")
        assert fraccionado.producto_origen == paquete
        assert (
            fraccionado.nombre,
            fraccionado.marca,
            fraccionado.modelo,
            fraccionado.categoria,
            fraccionado.tamano,
            fraccionado.tipo_medicion,
            fraccionado.es_expirable,
        ) == (
            "Bolsa de cemento 25 kg - a granel",
            paquete.marca,
            paquete.modelo,
            paquete.categoria,
            paquete.tamano,
            "Peso",
            False,
        )
        assert str(fraccionado.precio_venta) == "89.60"  # 2240,00 / 25, el kilo
        assert fraccionado.cant_stock == 0
        assert fraccionado.estado_stock == "Sin stock"
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Alta de producto", "Bolsa de cemento 25 kg y Bolsa de cemento 25 kg - a granel", True)
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        mensaje, lista = contenido.split('id="tabla-productos"', 1)
        assert "registrados con éxito" in mensaje and "a granel" in mensaje
        assert "cem001f" in lista
