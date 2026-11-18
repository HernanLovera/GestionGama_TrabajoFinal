"""
Pruebas de la pantalla de modificación de descuento por expiración (CU-92) —
Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-92, los contratos CO-107 y CO-108, sus DSD, RNF-05, RNF-10, RF-20,
RF-21 y las decisiones del autor D-149, D-153, D-155, D-201 y D-262 a D-268.

Del código existente se toman solo los nombres de las URL (editar_expiracion,
confirmar_editar_expiracion, volver_editar_expiracion, aplicar_editar_expiracion)
y el dato "form" que la pantalla entrega a la plantilla. Los nombres de los
campos son los del modelo (D-268).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"                          la confirmación de la modificación
  "modificado con éxito"                 la modificación se realizó (CU-92 paso 6)
  "comenzará a aplicarse inmediatamente" el descuento pasó a aplicarse (CU-92 alt. 5)
  "dejará de aplicarse"                  el descuento dejó de aplicarse
  "no tiene acceso"                      falta el permiso de modificar
  "no existe"                            el descuento no existe, está dado de baja o
                                         no es por expiración
  "no se pudo"                           falla inesperada
El nombre del descuento aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de modificar se quita ese permiso de
    la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

import html
import re
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, Descuento
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_FORMULARIO = "descuentos:editar_expiracion"
URL_GUARDAR = "descuentos:confirmar_editar_expiracion"  # "Guardar": pide la confirmación
URL_CANCELAR = "descuentos:volver_editar_expiracion"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "descuentos:aplicar_editar_expiracion"  # "Confirmar": guarda
URL_DESCUENTOS = "descuentos:descuentos"


# ---------------------------------------------------------------------------- ayudas


def en(dias):
    """La fecha dentro de `dias` días desde hoy."""
    return timezone.localdate() + timedelta(days=dias)


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def url(nombre, pk):
    return reverse(nombre, args=[pk])


def enviar(cliente, nombre, pk, datos):
    """Envía el formulario desde la pantalla (pedido de HTMX, sin recargar)."""
    return cliente.post(url(nombre, pk), datos, HTTP_HX_REQUEST="true")


def abrir(cliente, pk):
    return cliente.get(url(URL_FORMULARIO, pk), HTTP_HX_REQUEST="true")


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


def datos(**cambios):
    """Los datos modificables, como los envía el navegador (por defecto, los nuevos)."""
    enviados = {
        "nombre_desc": "Vencimiento latex 2027",
        "porcentaje_desc": "30",
        "dias_anticipacion": "12",
    }
    enviados.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return enviados


def sin_cambios(descuento):
    """El descuento conserva sus datos, en la base."""
    descuento.refresh_from_db()
    actuales = (descuento.nombre_desc, descuento.porcentaje_desc, descuento.dias_anticipacion)
    return actuales == ("Vencimiento latex", 25, 10)


def pestana_expiracion(cliente):
    """La pestaña por expiración, donde aparecen los mensajes al recargarse."""
    return pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "expiracion"}))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de modificarlos."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-92)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_modificar(usuario):
    """El empleado conserva el permiso de ver los descuentos, pero no el de modificar."""
    usuario.roles.set([rol_sin_permiso("descuentos.modificar_descuento_expiracion")])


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
# 19. MODIFICACIÓN DE DESCUENTO POR EXPIRACIÓN — CU-92, CO-107, CO-108,
#     D-262 a D-268
# ############################################################################


class TestAccesoModificarExpiracion:
    @pytest.mark.parametrize(
        "nombre_url", [URL_FORMULARIO, URL_GUARDAR, URL_CANCELAR, URL_CONFIRMAR]
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, desc_expiracion, nombre_url):
        """[CP-495]"""
        metodo = client.get if nombre_url == URL_FORMULARIO else client.post
        respuesta = metodo(url(nombre_url, desc_expiracion.pk))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_modificar_segun_el_permiso(
        self, request, cliente, desc_expiracion, con_permiso
    ):
        """[CP-496]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_modificar")

        contenido = pestana_expiracion(cliente)

        assert (url(URL_FORMULARIO, desc_expiracion.pk) in contenido) is con_permiso

    def test_sin_el_permiso_de_modificar(
        self, cliente, desc_expiracion, sin_permiso_de_modificar, anuncios
    ):
        """[CP-497]"""
        respuestas = [
            abrir(cliente, desc_expiracion.pk),
            enviar(cliente, URL_GUARDAR, desc_expiracion.pk, datos()),
            enviar(cliente, URL_CANCELAR, desc_expiracion.pk, datos()),
            enviar(cliente, URL_CONFIRMAR, desc_expiracion.pk, datos()),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert sin_cambios(desc_expiracion)
        assert anuncios == []


class TestModificarExpiracion:
    def test_formulario_con_sus_datos_actuales(self, cliente, desc_expiracion):
        """[CP-498]"""
        respuesta = abrir(cliente, desc_expiracion.pk)

        form = respuesta.context["form"]
        assert set(form.fields) == {"nombre_desc", "porcentaje_desc", "dias_anticipacion"}
        assert form["nombre_desc"].value() == "Vencimiento latex"
        assert str(form["porcentaje_desc"].value()) == "25"
        assert str(form["dias_anticipacion"].value()) == "10"
        # El producto, como información.
        contenido = pagina(respuesta)
        assert "latex interior 4 l" in contenido
        assert "lat004" in contenido

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "por_plazo"])
    @pytest.mark.parametrize("nombre_url", [URL_FORMULARIO, URL_GUARDAR, URL_CONFIRMAR])
    def test_descuento_que_no_se_puede_modificar(
        self, cliente, desc_expiracion, desc_plazo, anuncios, caso, nombre_url
    ):
        """[CP-499]"""
        if caso == "dado_de_baja":
            Descuento.objects.filter(pk=desc_expiracion.pk).update(baja=True)
            pk = desc_expiracion.pk
        elif caso == "por_plazo":
            pk = desc_plazo.pk
        else:
            pk = 999999

        if nombre_url == URL_FORMULARIO:
            respuesta = abrir(cliente, pk)
        else:
            respuesta = enviar(cliente, nombre_url, pk, datos())

        assert "no existe" in pagina(respuesta)
        assert sin_cambios(desc_expiracion)
        desc_plazo.refresh_from_db()
        assert (desc_plazo.nombre_desc, desc_plazo.porcentaje_desc) == ("Verano", 20)
        assert anuncios == []

    def test_guardar_pide_confirmacion_sin_modificar(self, cliente, desc_expiracion, anuncios):
        """[CP-500]"""
        contenido = pagina(enviar(cliente, URL_GUARDAR, desc_expiracion.pk, datos()))

        assert "está seguro" in contenido
        assert "&quot;vencimiento latex&quot;" in contenido  # el descuento que se modifica
        assert sin_cambios(desc_expiracion)
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_los_cambios(
        self, cliente, desc_expiracion, anuncios
    ):
        """[CP-501]"""
        respuesta = enviar(cliente, URL_CANCELAR, desc_expiracion.pk, datos())

        form = respuesta.context["form"]
        assert form["nombre_desc"].value() == "Vencimiento latex 2027"
        assert str(form["porcentaje_desc"].value()) == "30"
        assert str(form["dias_anticipacion"].value()) == "12"
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_expiracion)
        assert anuncios == []

    def test_confirmar_modifica_el_descuento(
        self, cliente, usuario, desc_expiracion, paquete, anuncios
    ):
        """[CP-502]"""
        producto = desc_expiracion.producto_id
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(60))])
        enviados = datos(producto=paquete.pk)  # el producto no se modifica: se ignora

        respuesta = enviar(cliente, URL_CONFIRMAR, desc_expiracion.pk, enviados)

        # La pantalla de descuentos se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        desc_expiracion.refresh_from_db()
        modificado = (
            desc_expiracion.nombre_desc,
            desc_expiracion.porcentaje_desc,
            desc_expiracion.dias_anticipacion,
        )
        assert modificado == ("Vencimiento latex 2027", 30, 12)
        # Lo demás no cambia: el producto, los lotes y el estado (el lote vence en 60
        # días, fuera de la anticipación).
        assert desc_expiracion.producto_id == producto
        lotes = [
            (lote.cant_unidades, lote.fecha_expiracion)
            for lote in desc_expiracion.producto.lotes.all()
        ]
        assert lotes == [(Decimal("30"), en(60))]
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.INACTIVO
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de descuento por expiración",
                "detalle": "Vencimiento latex 2027",
                "exito": True,
                "error": None,
            }
        ]
        # Al recargarse, el mensaje (con el nombre nuevo) aparece arriba de la lista,
        # sin aviso de cambio de estado.
        contenido = pestana_expiracion(cliente)
        mensaje = "descuento &quot;vencimiento latex 2027&quot; modificado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-descuentos"')
        assert "comenzará a aplicarse" not in contenido
        assert "dejará de aplicarse" not in contenido

    @pytest.mark.parametrize(
        "vence, dias, estado, aviso",
        [
            (15, "20", Descuento.EstadoDescuento.ACTIVO, "comenzará a aplicarse inmediatamente"),
            (5, "3", Descuento.EstadoDescuento.INACTIVO, "dejará de aplicarse"),
        ],
        ids=["pasa_a_aplicarse", "deja_de_aplicarse"],
    )
    def test_si_cambia_el_estado_se_avisa(
        self, cliente, desc_expiracion, vence, dias, estado, aviso
    ):
        """[CP-503]"""
        # Con 10 días de anticipación, un lote que vence en 15 días no aplica el
        # descuento y uno que vence en 5, sí.
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(vence))])

        enviar(cliente, URL_CONFIRMAR, desc_expiracion.pk, datos(dias_anticipacion=dias))

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == estado
        contenido = pestana_expiracion(cliente)
        assert "modificado con éxito" in contenido
        assert aviso in contenido

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"nombre_desc": None}, "nombre_desc"),
            ({"nombre_desc": "x" * 51}, "nombre_desc"),
            ({"porcentaje_desc": None}, "porcentaje_desc"),
            ({"porcentaje_desc": "0"}, "porcentaje_desc"),
            ({"porcentaje_desc": "100"}, "porcentaje_desc"),
            ({"porcentaje_desc": "2.5"}, "porcentaje_desc"),
            ({"porcentaje_desc": "abc"}, "porcentaje_desc"),
            ({"dias_anticipacion": None}, "dias_anticipacion"),
            ({"dias_anticipacion": "1"}, "dias_anticipacion"),
            ({"dias_anticipacion": "2.5"}, "dias_anticipacion"),
            ({"dias_anticipacion": "abc"}, "dias_anticipacion"),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, desc_expiracion, anuncios, cambios, campo
    ):
        """[CP-504]"""
        respuesta = enviar(cliente, URL_GUARDAR, desc_expiracion.pk, datos(**cambios))

        assert set(errores(respuesta)) == {campo}
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_expiracion)
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, esperado",
        [
            ({"porcentaje_desc": "1"}, ("Vencimiento latex 2027", 1, 12)),
            ({"porcentaje_desc": "99"}, ("Vencimiento latex 2027", 99, 12)),
            ({"dias_anticipacion": "2"}, ("Vencimiento latex 2027", 30, 2)),
            ({"nombre_desc": "x" * 50}, ("x" * 50, 30, 12)),
        ],
    )
    def test_valores_limite_validos(self, cliente, desc_expiracion, cambios, esperado):
        """[CP-505]"""
        enviados = datos(**cambios)

        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, desc_expiracion.pk, enviados))
        enviar(cliente, URL_CONFIRMAR, desc_expiracion.pk, enviados)

        desc_expiracion.refresh_from_db()
        modificado = (
            desc_expiracion.nombre_desc,
            desc_expiracion.porcentaje_desc,
            desc_expiracion.dias_anticipacion,
        )
        assert modificado == esperado

    def test_falla_inesperada_al_modificar(self, cliente, usuario, desc_expiracion, anuncios):
        """[CP-506]"""
        with patch.object(DescPorExpiracion, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_CONFIRMAR, desc_expiracion.pk, datos())

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert sin_cambios(desc_expiracion)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de descuento por expiración",
                "detalle": "Vencimiento latex 2027",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pestana_expiracion(cliente)
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-descuentos"')


# ############################################################################
# 21. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-413, D-416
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


class TestDatosControladosModificarExpiracion:
    def test_cancelar_con_los_datos_validados(self, cliente, desc_expiracion, anuncios):
        """[CP-812] paso 1"""
        enviados = datos(nombre_desc=" Vencimiento latex 2027 ", porcentaje_desc="030")

        respuesta = enviar(cliente, URL_CANCELAR, desc_expiracion.pk, enviados)

        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre_desc"].value() == "Vencimiento latex 2027"
        assert str(form["porcentaje_desc"].value()) == "30"
        assert str(form["dias_anticipacion"].value()) == "12"
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_expiracion)
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"dias_anticipacion": "1"}, "dias_anticipacion"),
            ({"porcentaje_desc": "abc"}, "porcentaje_desc"),
        ],
        ids=["un_dia", "porcentaje_abc"],
    )
    def test_cancelar_con_datos_alterados(self, cliente, desc_expiracion, anuncios, cambios, campo):
        """[CP-812] paso 2"""
        respuesta = enviar(cliente, URL_CANCELAR, desc_expiracion.pk, datos(**cambios))

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_expiracion)
        assert anuncios == []

    def test_la_confirmacion_lleva_los_datos_validados(self, cliente, desc_expiracion, anuncios):
        """[CP-814] paso 2"""
        enviados = datos(
            nombre_desc=" Vencimiento latex 2027 ", porcentaje_desc="030", dias_anticipacion="012"
        )

        respuesta = enviar(cliente, URL_GUARDAR, desc_expiracion.pk, enviados)

        assert "está seguro" in pagina(respuesta)
        assert ocultos(respuesta) == {
            "nombre_desc": ["Vencimiento latex 2027"],
            "porcentaje_desc": ["30"],
            "dias_anticipacion": ["12"],
        }
        assert sin_cambios(desc_expiracion)
        assert anuncios == []


# ############################################################################
# LOS DÍAS DE ANTICIPACIÓN FUERA DE RANGO — D-702
# ############################################################################


@pytest.mark.django_db
class TestDiasFueraDeRangoModificacion:
    def test_los_dias_fuera_de_rango(self, cliente, desc_expiracion, anuncios):
        """[CP-1310] Paso 2."""
        for valor in ("4381", "9" * 31):
            respuesta = enviar(
                cliente, URL_GUARDAR, desc_expiracion.pk, datos(dias_anticipacion=valor)
            )
            assert errores(respuesta)["dias_anticipacion"] == [
                "Los días de anticipación no pueden superar 4.380."
            ], valor
        assert sin_cambios(desc_expiracion)
        assert anuncios == []


# ############################################################################
# 25. CAJA BLANCA DE LA MODIFICACIÓN POR EXPIRACIÓN — D-914, D-915
# ############################################################################


class TestCajaBlancaModificarExpiracion:
    def test_al_confirmar_el_descuento_se_dio_de_baja(self, cliente, desc_expiracion, anuncios):
        """[CP-1642]"""
        modificar = DescPorExpiracion.modificar

        def con_una_baja_en_el_medio(descuento, *args, **kwargs):
            # Entre el control de la pantalla y el guardado, otro usuario lo da de baja.
            DescPorExpiracion.objects.get(pk=descuento.pk).dar_baja()
            return modificar(descuento, *args, **kwargs)

        with patch.object(DescPorExpiracion, "modificar", con_una_baja_en_el_medio):
            respuesta = enviar(cliente, URL_CONFIRMAR, desc_expiracion.pk, datos())

        assert "HX-Refresh" not in respuesta.headers
        assert respuesta.context["form"].non_field_errors() == ["El descuento está dado de baja."]
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.baja is True
        assert sin_cambios(desc_expiracion)
        assert anuncios == []

    def test_al_confirmar_un_dato_invalido(self, cliente, desc_expiracion, anuncios):
        """[CP-1649]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, desc_expiracion.pk, datos(porcentaje_desc="100"))

        assert "HX-Refresh" not in respuesta.headers
        assert "porcentaje_desc" in errores(respuesta)
        desc_expiracion.refresh_from_db()
        assert sin_cambios(desc_expiracion)
        assert anuncios == []
