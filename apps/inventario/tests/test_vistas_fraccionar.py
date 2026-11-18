"""
Pruebas de la pantalla de fraccionamiento de productos (CU-25) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base (el stock de los dos productos), lo que se
anuncia para las notificaciones y el aviso a proveedores para la reposición.

Fuentes: CU-25, los contratos CO-28 y CO-29, el DSS de CU-25, los DSD de CO-28 y
CO-29, RF-03, RF-04, RF-20, RNF-05, RNF-10, los puntos de contacto DEP-07b y DEP-11
y las decisiones del autor D-69, D-70, D-72, D-75, D-129 a D-138, D-217, D-256 a
D-259 y D-260.

Del código existente se toman solo los nombres de las URL (fraccionar_producto,
confirmar_fraccionar, volver_fraccionar, aplicar_fraccionar), que ahora reciben el
id del empaquetado (D-130), el nombre del campo (cantidad_a_fraccionar, el de
CO-29) y el dato "form" que la pantalla entrega a la plantilla (D-89).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"                    la confirmación (D-129)
  "por debajo del umbral mínimo"   la advertencia del umbral (CU-25 paso 5)
  "éxito"                          el fraccionamiento se realizó (CU-25 paso 8)
  "no tiene acceso"                falta el permiso de fraccionar (D-132)
  "no existe"                      el producto no existe o está dado de baja (D-133)
  "es no fraccionable"             es un fraccionado o un empaquetado no fraccionable
  "no hay paquetes disponibles"    el paquete no tiene stock (D-134)
  "no se pudo"                     falla inesperada (D-135)
  "no se pudo solicitar la carga"  falla de descuentos al pedir la carga de lotes (D-259)
El nombre del producto aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos (DEP-08): para un usuario sin el permiso de fraccionar se quita ese
    permiso de la respuesta provisoria de permisos;
  - proveedores (DEP-05): iniciar_reposicion_automatica, donde lo usa el modelo al
    confirmarse el fraccionamiento (D-70);
  - descuentos (DEP-07b): solicitar_carga_de_lotes, en la pantalla (D-259). Los
    lotes son del producto (D-710): el fraccionamiento los descuenta y arma la
    propuesta con los lotes reales (D-716); CP-268 usa también el módulo real;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado del fraccionado
    lanza DatabaseError.
"""

import html
import re
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import ProductoEmpaquetado, ProductoFraccionado
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_FORMULARIO = "inventario:fraccionar_producto"
URL_GUARDAR = "inventario:confirmar_fraccionar"  # "Guardar": pide la confirmación
URL_CANCELAR = "inventario:volver_fraccionar"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "inventario:aplicar_fraccionar"  # "Confirmar": fracciona
URL_INVENTARIO = "inventario:inventario"
URLS_POST = [URL_GUARDAR, URL_CANCELAR, URL_CONFIRMAR]
REPOSICION = "apps.inventario.models.iniciar_reposicion_automatica"  # DEP-05
CARGA_DE_LOTES = "apps.inventario.views.productos.solicitar_carga_de_lotes"  # DEP-07b
VENTANA_DE_LOTES = "/descuentos/ventana-de-lotes/"  # lo que devuelve DEP-07b simulado
CAMPO = "cantidad_a_fraccionar"
ADVERTENCIA = "por debajo del umbral mínimo"


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto_visible(respuesta):
    """El texto que lee el usuario: sin etiquetas, sin espacios de más y en minúsculas."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas)).replace(" .", ".")


def url(nombre, producto):
    return reverse(nombre, args=[producto.pk])


def enviar(cliente, nombre, producto, cantidad=None):
    """Envía el pedido desde la pantalla (HTMX, sin recargar), con la cantidad si corresponde."""
    datos = {} if cantidad is None else {CAMPO: cantidad}
    return cliente.post(url(nombre, producto), datos, HTTP_HX_REQUEST="true")


def pedir_formulario(cliente, producto):
    return cliente.get(url(URL_FORMULARIO, producto), HTTP_HX_REQUEST="true")


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


def stocks(paquete, fraccionado):
    """Stock guardado del paquete y de su fraccionado."""
    paquete.refresh_from_db()
    fraccionado.refresh_from_db()
    return paquete.cant_stock, fraccionado.cant_stock


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de fraccionar productos (D-132)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-25)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_fraccionar(usuario):
    """El empleado conserva el permiso de ver el inventario, pero no el de fraccionar (DEP-08)."""
    usuario.roles.set([rol_sin_permiso("inventario.fraccionar_producto")])


@pytest.fixture
def reposicion():
    """Proveedores simulado (DEP-05): se registra cada pedido de reposición."""
    with patch(REPOSICION) as simulado:
        yield simulado


@pytest.fixture
def expirable(fraccionado):
    """CLV001 y su fraccionado CLV001F, expirables (por unidades, 100 por paquete)."""
    ProductoEmpaquetado.objects.filter(pk=fraccionado.producto_origen.pk).update(es_expirable=True)
    ProductoFraccionado.objects.filter(pk=fraccionado.pk).update(es_expirable=True)
    return ProductoFraccionado.objects.get(pk=fraccionado.pk)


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
# 16. FRACCIONAMIENTO DE PRODUCTOS (PANTALLA) — CU-25, CO-28, CO-29, D-69, D-70,
#     D-75, D-129 a D-138
# ############################################################################


class TestAccesoFraccionar:
    @pytest.mark.parametrize(
        "nombre_url, metodo",
        [(URL_FORMULARIO, "get")] + [(nombre, "post") for nombre in URLS_POST],
    )
    def test_sin_sesion_se_pide_iniciar_sesion(
        self, client, paquete_fraccionable, nombre_url, metodo
    ):
        """[CP-248]"""
        respuesta = getattr(client, metodo)(url(nombre_url, paquete_fraccionable))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_fraccionar_segun_el_permiso(self, request, cliente, fraccionado, con_permiso):
        """[CP-250]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_fraccionar")

        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        boton = url(URL_FORMULARIO, fraccionado.producto_origen)
        assert (boton in contenido) is con_permiso

    def test_boton_de_fraccionar_solo_en_los_empaquetados_fraccionables(
        self, cliente, paquete, fraccionado
    ):
        """[CP-251]"""
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        # Una sola vez, en la fila del paquete fraccionable (el botón lo nombra), y no en
        # la de su fraccionado.
        assert contenido.count(url(URL_FORMULARIO, fraccionado.producto_origen)) == 1
        assert 'aria-label="fraccionar paquetes de caja de clavos 2 pulgadas"' in contenido
        assert url(URL_FORMULARIO, paquete) not in contenido  # no fraccionable

    def test_sin_el_permiso_de_fraccionar(
        self, cliente, fraccionado, sin_permiso_de_fraccionar, anuncios
    ):
        """[CP-252]"""
        paquete = fraccionado.producto_origen
        respuestas = [pedir_formulario(cliente, paquete)]
        respuestas += [enviar(cliente, nombre, paquete, "2") for nombre in URLS_POST]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []


class TestFraccionar:
    @pytest.mark.parametrize(
        "caso, textos",
        [
            (
                "unidades",
                [
                    'el producto "caja de clavos 2 pulgadas" posee 40 paquetes disponibles para '
                    "fraccionar. cada paquete contiene 100 unidades.",
                    "se fraccionarán 0 paquetes y se sumarán 0 unidades al producto "
                    '"caja de clavos 2 pulgadas - a granel".',
                ],
            ),
            (
                "peso",
                [
                    'el producto "bolsa de cemento 25 kg" posee 12 paquetes disponibles para '
                    "fraccionar. cada paquete contiene 25 kg.",
                    "se fraccionarán 0 paquetes y se sumarán 0 kg al producto "
                    '"bolsa de cemento 25 kg - a granel".',
                ],
            ),
            (
                "peso_con_decimales",
                [
                    'el producto "bolsa de cal" posee 8 paquetes disponibles para fraccionar. '
                    "cada paquete contiene 12,5 kg.",
                ],
            ),
            (
                "un_paquete",
                [
                    'el producto "caja de clavos 2 pulgadas" posee 1 paquete disponible para '
                    "fraccionar.",
                ],
            ),
        ],
    )
    def test_formulario_con_los_datos_del_paquete(self, request, cliente, caso, textos):
        """[CP-253]"""
        if caso == "peso_con_decimales":
            datos = request.getfixturevalue("datos_paquete")
            paquete = ProductoEmpaquetado.crear(
                **dict(
                    datos,
                    nombre="Bolsa de cal",
                    cod_producto="CAL001",
                    tipo_medicion="Peso",
                    cant_paquete=Decimal("12.5"),
                    es_fraccionable=True,
                    cod_fraccionable="CAL001F",
                    cant_stock=Decimal("8"),
                )
            )
        elif caso == "peso":
            paquete = request.getfixturevalue("paquete_por_peso")
        else:
            paquete = request.getfixturevalue("paquete_fraccionable")
            if caso == "un_paquete":
                ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(cant_stock=1)

        respuesta = pedir_formulario(cliente, paquete)

        assert set(respuesta.context["form"].fields) == {CAMPO}
        contenido = texto_visible(respuesta)
        for texto in textos:
            assert texto in contenido

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja"])
    @pytest.mark.parametrize("nombre_url", [URL_FORMULARIO] + URLS_POST)
    def test_producto_inexistente_o_dado_de_baja(
        self, cliente, paquete_fraccionable, anuncios, caso, nombre_url
    ):
        """[CP-254]"""
        if caso == "inexistente":
            pk = 999999
        else:
            ProductoEmpaquetado.objects.filter(pk=paquete_fraccionable.pk).update(baja=True)
            pk = paquete_fraccionable.pk

        if nombre_url == URL_FORMULARIO:
            respuesta = cliente.get(reverse(nombre_url, args=[pk]), HTTP_HX_REQUEST="true")
        else:
            respuesta = cliente.post(
                reverse(nombre_url, args=[pk]), {CAMPO: "2"}, HTTP_HX_REQUEST="true"
            )

        assert "el producto no existe" in pagina(respuesta)
        assert anuncios == []

    @pytest.mark.parametrize("caso", ["fraccionado", "no_fraccionable"])
    @pytest.mark.parametrize("nombre_url", [URL_FORMULARIO] + URLS_POST)
    def test_producto_no_fraccionable(self, request, cliente, anuncios, caso, nombre_url):
        """[CP-255]"""
        producto = request.getfixturevalue("fraccionado" if caso == "fraccionado" else "paquete")
        stock = producto.cant_stock

        if nombre_url == URL_FORMULARIO:
            respuesta = pedir_formulario(cliente, producto)
        else:
            respuesta = enviar(cliente, nombre_url, producto, "2")

        assert "el producto es no fraccionable" in pagina(respuesta)
        producto.refresh_from_db()
        assert producto.cant_stock == stock
        assert anuncios == []

    @pytest.mark.parametrize("nombre_url", [URL_FORMULARIO, URL_GUARDAR, URL_CONFIRMAR])
    def test_sin_paquetes_disponibles(self, cliente, fraccionado, anuncios, nombre_url):
        """[CP-256]"""
        paquete = fraccionado.producto_origen
        ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(cant_stock=0)

        if nombre_url == URL_FORMULARIO:
            respuesta = pedir_formulario(cliente, paquete)
        else:
            respuesta = enviar(cliente, nombre_url, paquete, "1")

        contenido = pagina(respuesta)
        assert "no hay paquetes disponibles para fraccionar" in contenido
        assert f'name="{CAMPO}"' not in contenido  # no deja ingresar una cantidad
        assert stocks(paquete, fraccionado) == (Decimal("0"), Decimal("0"))
        assert anuncios == []

    @pytest.mark.parametrize(
        "cantidad, texto",
        [
            ("2", "fraccionar 2 paquetes de &quot;caja de clavos 2 pulgadas&quot;"),
            ("1", "fraccionar 1 paquete de &quot;caja de clavos 2 pulgadas&quot;"),
        ],
    )
    def test_guardar_pide_confirmacion_sin_fraccionar(
        self, cliente, fraccionado, anuncios, cantidad, texto
    ):
        """[CP-257]"""
        paquete = fraccionado.producto_origen

        contenido = pagina(enviar(cliente, URL_GUARDAR, paquete, cantidad))

        assert "está seguro" in contenido
        assert texto in contenido
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []

    # Stock 40, umbral 10: con 30 queda en 10 (igual al umbral, "Stock ideal") y con 31
    # queda en 9, por debajo.
    @pytest.mark.parametrize("cantidad, advierte", [("30", False), ("31", True)])
    def test_advertencia_si_queda_por_debajo_del_umbral(
        self, cliente, fraccionado, cantidad, advierte
    ):
        """[CP-258]"""
        contenido = pagina(enviar(cliente, URL_GUARDAR, fraccionado.producto_origen, cantidad))

        assert "está seguro" in contenido
        assert (ADVERTENCIA in contenido) is advierte
        assert ("reposición automática" in contenido) is advierte

    def test_cancelar_vuelve_al_formulario_con_la_cantidad(self, cliente, fraccionado):
        """[CP-259]"""
        paquete = fraccionado.producto_origen

        respuesta = enviar(cliente, URL_CANCELAR, paquete, "2")

        assert str(respuesta.context["form"][CAMPO].value()) == "2"
        assert "está seguro" not in pagina(respuesta)
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))

    @pytest.mark.parametrize(
        "cantidad, stock_paquete, stock_fraccionado, detalle, mensaje",
        [
            (
                "2",
                "38",
                "200",
                '2 paquetes de "Caja de clavos 2 pulgadas" → '
                '200 unidades de "Caja de clavos 2 pulgadas - a granel"',
                "se fraccionaron 2 paquetes de &quot;caja de clavos 2 pulgadas&quot; con éxito",
            ),
            (
                "1",
                "39",
                "100",
                '1 paquete de "Caja de clavos 2 pulgadas" → '
                '100 unidades de "Caja de clavos 2 pulgadas - a granel"',
                "se fraccionó 1 paquete de &quot;caja de clavos 2 pulgadas&quot; con éxito",
            ),
        ],
    )
    def test_confirmar_fracciona(
        self,
        cliente,
        usuario,
        fraccionado,
        anuncios,
        reposicion,
        cantidad,
        stock_paquete,
        stock_fraccionado,
        detalle,
        mensaje,
    ):
        """[CP-260]"""
        paquete = fraccionado.producto_origen

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, cantidad)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert stocks(paquete, fraccionado) == (Decimal(stock_paquete), Decimal(stock_fraccionado))
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Fraccionamiento de producto",
                "detalle": detalle,
                "exito": True,
                "error": None,
            }
        ]
        reposicion.assert_not_called()
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    def test_confirmar_un_producto_por_peso(self, cliente, usuario, fraccionado_por_peso, anuncios):
        """[CP-261]"""
        paquete = fraccionado_por_peso.producto_origen

        enviar(cliente, URL_CONFIRMAR, paquete, "3")

        assert stocks(paquete, fraccionado_por_peso) == (Decimal("9"), Decimal("75"))
        assert anuncios[0]["detalle"] == (
            '3 paquetes de "Bolsa de cemento 25 kg" → 75 kg de "Bolsa de cemento 25 kg - a granel"'
        )

    def test_confirmar_por_debajo_del_umbral_inicia_la_reposicion(
        self, cliente, fraccionado, anuncios, reposicion, django_capture_on_commit_callbacks
    ):
        """[CP-262]"""
        paquete = fraccionado.producto_origen

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "35")  # 40 → 5, umbral 10

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert stocks(paquete, fraccionado) == (Decimal("5"), Decimal("3500"))
        reposicion.assert_called_once()
        assert reposicion.call_args.args[0].pk == paquete.pk
        assert len(anuncios) == 1 and anuncios[0]["exito"] is True

    @pytest.mark.parametrize("cantidad", ["", "0", "-1", "1.5", "dos"])
    def test_una_cantidad_invalida_se_informa_en_su_campo(
        self, cliente, fraccionado, anuncios, cantidad
    ):
        """[CP-263]"""
        paquete = fraccionado.producto_origen

        respuesta = enviar(cliente, URL_GUARDAR, paquete, cantidad)

        assert CAMPO in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []

    def test_una_cantidad_mayor_al_stock_informa_los_paquetes_disponibles(
        self, cliente, fraccionado, anuncios
    ):
        """[CP-264]"""
        paquete = fraccionado.producto_origen

        respuesta = enviar(cliente, URL_GUARDAR, paquete, "41")

        assert any("40" in error for error in errores(respuesta)[CAMPO])
        assert "está seguro" not in pagina(respuesta)
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []

    def test_fraccionar_todo_el_stock(self, cliente, fraccionado):
        """[CP-265]"""
        paquete = fraccionado.producto_origen

        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, paquete, "40"))

        enviar(cliente, URL_CONFIRMAR, paquete, "40")

        assert stocks(paquete, fraccionado) == (Decimal("0"), Decimal("4000"))
        assert paquete.estado_stock == "Sin stock"

    @pytest.mark.parametrize("cantidad", ["0", "41"])
    def test_al_confirmar_una_cantidad_invalida(self, cliente, fraccionado, anuncios, cantidad):
        """[CP-266]"""
        paquete = fraccionado.producto_origen

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, cantidad)

        assert "HX-Refresh" not in respuesta.headers
        assert CAMPO in errores(respuesta)
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []

    def test_falla_inesperada_al_fraccionar(
        self, cliente, usuario, fraccionado, anuncios, reposicion
    ):
        """[CP-267]"""
        paquete = fraccionado.producto_origen

        with patch.object(
            ProductoFraccionado, "save", side_effect=DatabaseError("conexión perdida")
        ):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Fraccionamiento de producto",
                "detalle": (
                    'Se intentó fraccionar 2 paquetes de "Caja de clavos 2 pulgadas". '
                    "El stock no cambió."
                ),
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        reposicion.assert_not_called()
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-productos"')


# ############################################################################
# 17. LOTES AL FRACCIONAR — CU-91, DEP-07b, D-52, D-72, D-137, D-256 a D-259, D-716
# ############################################################################


VENCE = date(2026, 12, 31)


def con_lote(paquete):
    """Carga los 40 paquetes de CLV001 en un lote que vence el 31/12/2026."""
    ProductoEmpaquetado.objects.get(pk=paquete.pk).cargar_lotes([(Decimal("40"), VENCE)])


class TestLotesAlFraccionar:
    @pytest.mark.parametrize("con_lotes", [True, False], ids=["con_propuesta", "sin_propuesta"])
    def test_al_fraccionar_un_expirable_se_pide_la_carga_de_lotes(
        self, cliente, usuario, expirable, anuncios, con_lotes
    ):
        """[CP-490]"""
        paquete = expirable.producto_origen
        if con_lotes:
            con_lote(paquete)
        propuesta = [(VENCE, Decimal("200"))] if con_lotes else []

        with patch(CARGA_DE_LOTES, return_value=VENTANA_DE_LOTES) as solicitar:
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        # Se fracciona y, después, se pide la carga con el fraccionado y la propuesta.
        assert stocks(paquete, expirable) == (Decimal("38"), Decimal("200"))
        assert [anuncio["exito"] for anuncio in anuncios] == [True]
        solicitar.assert_called_once()
        pedido, producto, recibida = solicitar.call_args.args
        assert pedido.user == usuario
        assert producto.pk == expirable.pk
        assert recibida == propuesta
        # La respuesta lleva a la ventana que devolvió descuentos, sin recargar.
        assert respuesta.status_code == 302
        assert respuesta.url == VENTANA_DE_LOTES
        assert "HX-Refresh" not in respuesta.headers
        # El mensaje del fraccionamiento aparece cuando, al final, se recarga.
        assert "con éxito" in pagina(cliente.get(reverse(URL_INVENTARIO)))

    @pytest.mark.parametrize("caso", ["no_expirable", "sin_carga", "fraccionamiento_fallido"])
    def test_cuando_no_se_abre_la_carga_de_lotes(self, request, cliente, fraccionado, caso):
        """[CP-491]"""
        producto = fraccionado if caso == "no_expirable" else request.getfixturevalue("expirable")
        paquete = producto.producto_origen
        if caso != "no_expirable":
            con_lote(paquete)

        with patch(CARGA_DE_LOTES, return_value=None) as solicitar:
            if caso == "fraccionamiento_fallido":
                with patch.object(
                    ProductoFraccionado, "save", side_effect=DatabaseError("conexión perdida")
                ):
                    respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")
            else:
                respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        # Sin propuesta (no expirable), o si falló el fraccionamiento, no se pide; si
        # descuentos no abre la carga (por ejemplo, sin el permiso), se recarga.
        if caso == "sin_carga":
            solicitar.assert_called_once()
        else:
            solicitar.assert_not_called()
        assert respuesta.headers.get("HX-Refresh") == "true"

    def test_falla_de_descuentos_al_pedir_la_carga(self, cliente, expirable, anuncios):
        """[CP-492]"""
        paquete = expirable.producto_origen
        con_lote(paquete)

        with patch(CARGA_DE_LOTES, side_effect=RuntimeError("Falla del módulo")):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        # El fraccionamiento no se deshace: se recarga con el éxito y un aviso.
        assert stocks(paquete, expirable) == (Decimal("38"), Decimal("200"))
        assert [anuncio["exito"] for anuncio in anuncios] == [True]
        assert respuesta.headers.get("HX-Refresh") == "true"
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "con éxito" in contenido
        assert (
            "no se pudo solicitar la carga de lotes de "
            "&quot;caja de clavos 2 pulgadas - a granel&quot;. "
            "puede cargarlos desde la pantalla de inventario" in contenido
        )

    def test_la_propuesta_de_lotes_abre_la_carga_de_lotes(self, cliente, expirable):
        """[CP-268]"""
        # El paquete y su fraccionado tienen descuento por expiración, con los 40
        # paquetes cargados en un lote que vence en 30 días.
        paquete = ProductoEmpaquetado.objects.get(pk=expirable.producto_origen.pk)
        vence = timezone.localdate() + timedelta(days=30)
        DescPorExpiracion.crear("Vto clavos", 20, 5, paquete).producto.cargar_lotes(
            [(Decimal("40"), vence)]
        )
        del_fraccionado = DescPorExpiracion.crear("Vto clavos sueltos", 30, 5, expirable)

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        # Se abre la propuesta del fraccionado: un lote con la fecha del lote
        # descontado del paquete y 2 paquetes × 100 unidades (D-72).
        assert respuesta.status_code == 302
        assert respuesta.url == reverse("inventario:propuesta_lotes", args=[expirable.pk])
        ventana = pagina(cliente.get(respuesta.url, HTTP_HX_REQUEST="true"))
        assert vence.strftime("%d/%m/%Y") in ventana
        assert "la propuesta carga 200 de las 200 unidades por cargar" in ventana

        # Al aceptarla, el fraccionado queda con su lote.
        aceptar = reverse("inventario:aceptar_propuesta", args=[expirable.pk])
        assert cliente.post(aceptar, HTTP_HX_REQUEST="true").headers.get("HX-Refresh") == "true"
        assert [
            (lote.fecha_expiracion, lote.cant_unidades)
            for lote in del_fraccionado.producto.lotes.all()
        ] == [(vence, Decimal("200"))]

    def test_fraccionar_sin_descuentos_abre_la_propuesta(self, cliente, expirable):
        """[CP-1330]"""
        # CLV001 y CLV001F son expirables y no tienen descuentos; los 40 paquetes
        # están en un lote que vence en 30 días.
        paquete = ProductoEmpaquetado.objects.get(pk=expirable.producto_origen.pk)
        vence = timezone.localdate() + timedelta(days=30)
        paquete.cargar_lotes([(Decimal("40"), vence)])
        assert not DescPorExpiracion.objects.exists()

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        assert respuesta.status_code == 302
        assert respuesta.url == reverse("inventario:propuesta_lotes", args=[expirable.pk])
        ventana = pagina(cliente.get(respuesta.url, HTTP_HX_REQUEST="true"))
        assert vence.strftime("%d/%m/%Y") in ventana
        assert "la propuesta carga 200 de las 200 unidades por cargar" in ventana

        aceptar = reverse("inventario:aceptar_propuesta", args=[expirable.pk])
        assert cliente.post(aceptar, HTTP_HX_REQUEST="true").headers.get("HX-Refresh") == "true"
        assert [(lote.fecha_expiracion, lote.cant_unidades) for lote in expirable.lotes.all()] == [
            (vence, Decimal("200"))
        ]

    @pytest.mark.parametrize("sin_cargar", [0, 50], ids=["carga_todo", "faltan_unidades"])
    def test_un_lote_del_paquete_que_se_descuenta_entero(self, cliente, expirable, sin_cargar):
        """[CP-494]"""
        # El caso que encontró el autor: el primer lote del paquete (5 paquetes) es
        # más chico que lo que se fracciona (6), así que se descuenta entero y su
        # cantidad viene de la base, con dos decimales.
        paquete = ProductoEmpaquetado.objects.get(pk=expirable.producto_origen.pk)
        hoy = timezone.localdate()
        primero, segundo = hoy + timedelta(days=10), hoy + timedelta(days=30)
        del_paquete = DescPorExpiracion.crear("Vto clavos", 20, 5, paquete)
        del_paquete.producto.cargar_lotes([(Decimal("5"), primero), (Decimal("35"), segundo)])
        del_fraccionado = DescPorExpiracion.crear("Vto clavos sueltos", 30, 5, expirable)
        # Con "faltan_unidades", el fraccionado ya tenía 50 unidades sin cargar.
        ProductoFraccionado.objects.filter(pk=expirable.pk).update(cant_stock=sin_cargar)

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "6")

        # El fraccionamiento descontó los lotes del paquete y abre la propuesta.
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in del_paquete.producto.lotes.all()
        ] == [(Decimal("34"), segundo)]
        assert respuesta.url == reverse("inventario:propuesta_lotes", args=[expirable.pk])
        cliente.get(respuesta.url, HTTP_HX_REQUEST="true")

        aceptar = reverse("inventario:aceptar_propuesta", args=[expirable.pk])
        respuesta = cliente.post(aceptar, HTTP_HX_REQUEST="true")

        esperado = [(primero, Decimal("500")), (segundo, Decimal("100"))]
        if sin_cargar:
            # La propuesta no carga todo: se completa en la carga y se confirma.
            assert "cargue las 50 unidades restantes para continuar" in pagina(respuesta)
            cliente.post(
                reverse("inventario:agregar_lote", args=[expirable.pk]),
                {"cantidad": "50", "fecha": (hoy + timedelta(days=5)).isoformat()},
                HTTP_HX_REQUEST="true",
            )
            respuesta = cliente.post(
                reverse("inventario:aplicar_lotes", args=[expirable.pk]),
                HTTP_HX_REQUEST="true",
            )
            esperado = [(hoy + timedelta(days=5), Decimal("50"))] + esperado
        # Se guarda sin errores y recarga la pantalla.
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert [
            (lote.fecha_expiracion, lote.cant_unidades)
            for lote in del_fraccionado.producto.lotes.order_by("fecha_expiracion")
        ] == esperado


# ############################################################################
# 23. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-418, D-421
# ############################################################################


class TestDatosControladosFraccionar:
    def test_cancelar_con_la_cantidad_validada(self, cliente, fraccionado, anuncios):
        """[CP-820] paso 1"""
        paquete = fraccionado.producto_origen

        respuesta = enviar(cliente, URL_CANCELAR, paquete, "02")

        form = respuesta.context["form"]
        assert not form.errors
        assert str(form[CAMPO].value()) == "2"
        assert "está seguro" not in pagina(respuesta)
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []

    @pytest.mark.parametrize(
        "cantidad, mensaje",
        [
            ("abc", "Debe fraccionar una cantidad entera de al menos un paquete."),
            (
                "41",
                "La cantidad a fraccionar supera el stock disponible. "
                "(Hay 40 paquetes disponibles).",
            ),
        ],
    )
    def test_cancelar_con_una_cantidad_alterada(
        self, cliente, fraccionado, anuncios, cantidad, mensaje
    ):
        """[CP-820] paso 2"""
        paquete = fraccionado.producto_origen

        respuesta = enviar(cliente, URL_CANCELAR, paquete, cantidad)

        assert errores(respuesta) == {CAMPO: [mensaje]}
        assert "está seguro" not in pagina(respuesta)
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []


# ############################################################################
# 27. CAJA BLANCA DEL FRACCIONAMIENTO — D-910, D-911
# ############################################################################


PENDIENTES = (
    "apps.inventario.models.producto_en_pedido_pendiente",  # DEP-01
    "apps.inventario.models.producto_en_consulta_pendiente",  # DEP-02
    "apps.inventario.models.producto_en_reserva_pendiente",  # DEP-03
)


class TestCajaBlancaFraccionar:
    def test_el_modelo_rechaza_la_cantidad_al_confirmar(
        self, cliente, fraccionado, anuncios, reposicion
    ):
        """[CP-1631]"""
        paquete = fraccionado.producto_origen
        fraccionar = ProductoEmpaquetado.fraccionar

        def con_una_venta_en_el_medio(producto, cantidad):
            # Entre el control de la pantalla y el fraccionamiento, una venta deja 1 paquete.
            ProductoEmpaquetado.objects.filter(pk=producto.pk).update(cant_stock=Decimal("1"))
            return fraccionar(producto, cantidad)

        with patch.object(ProductoEmpaquetado, "fraccionar", con_una_venta_en_el_medio):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        assert "HX-Refresh" not in respuesta.headers
        assert errores(respuesta) == {
            CAMPO: ["La cantidad a fraccionar supera el stock disponible."]
        }
        assert stocks(paquete, fraccionado) == (Decimal("1"), Decimal("0"))
        assert anuncios == []
        reposicion.assert_not_called()

    def test_el_producto_se_dio_de_baja_al_confirmar(
        self, cliente, fraccionado, anuncios, reposicion
    ):
        """[CP-1633]"""
        paquete = fraccionado.producto_origen
        fraccionar = ProductoEmpaquetado.fraccionar

        def con_una_baja_en_el_medio(producto, cantidad):
            # Entre el control de la pantalla y el fraccionamiento, otro usuario lo da de baja.
            otro = ProductoEmpaquetado.objects.get(pk=producto.pk)
            with (
                patch(PENDIENTES[0], return_value=False),
                patch(PENDIENTES[1], return_value=False),
                patch(PENDIENTES[2], return_value=False),
                patch("apps.inventario.models.quitar_de_descuentos"),
            ):
                otro.dar_baja()
            return fraccionar(producto, cantidad)

        with patch.object(ProductoEmpaquetado, "fraccionar", con_una_baja_en_el_medio):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")

        assert "HX-Refresh" not in respuesta.headers
        assert respuesta.context["form"].non_field_errors() == [
            "No se puede fraccionar: el producto está dado de baja."
        ]
        assert "no se puede fraccionar: el producto está dado de baja." in texto_visible(respuesta)
        paquete.refresh_from_db()
        assert paquete.baja is True
        assert stocks(paquete, fraccionado) == (Decimal("40"), Decimal("0"))
        assert anuncios == []
        reposicion.assert_not_called()


# ############################################################################
# 29. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-25, D-947
# ############################################################################


class TestRecorridoCompletoDelFraccionamiento:
    def test_recorrido_completo_del_fraccionamiento(
        self, cliente, usuario, datos_paquete, anuncios, reposicion
    ):
        """[CP-1700]"""
        paquete = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                cant_paquete=Decimal("25"),
                es_fraccionable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("12"),
                umbral_minimo=5,
            )
        )
        fraccionado = paquete.producto_fraccionado

        # 1. El botón de la lista abre la ventana con los datos del paquete.
        assert url(URL_FORMULARIO, paquete) in pagina(cliente.get(reverse(URL_INVENTARIO)))
        ventana = pedir_formulario(cliente, paquete)
        assert set(ventana.context["form"].fields) == {CAMPO}
        visible = texto_visible(ventana)
        assert "posee 12 paquetes disponibles para fraccionar" in visible
        assert "25 kg" in visible

        # 2. "Guardar" pide la confirmación sin fraccionar.
        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, paquete, "2"))
        assert stocks(paquete, fraccionado) == (Decimal("12"), Decimal("0"))

        # 3. "Confirmar" fracciona, recalcula los estados, recarga y lo anuncia.
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "2")
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert stocks(paquete, fraccionado) == (Decimal("10"), Decimal("50"))
        assert (paquete.estado_stock, fraccionado.estado_stock) == ("Stock ideal", "Stock ideal")
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (usuario, "Fraccionamiento de producto", True)
        ]
        reposicion.assert_not_called()
        mensaje = pagina(cliente.get(reverse(URL_INVENTARIO))).split('id="tabla-productos"')[0]
        assert "con éxito" in mensaje
