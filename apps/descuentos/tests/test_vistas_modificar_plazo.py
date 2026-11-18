"""
Pruebas de la pantalla de modificación de descuento por plazo (CU-88) — Gestión
Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-88, su DSS, los contratos CO-98 y CO-99, sus DSD, RNF-04, RNF-10,
RF-20, RF-21 y las decisiones del autor D-149, D-153, D-167 y D-196 a D-200.

Del código existente se toman solo los nombres de las URL (editar_plazo,
confirmar_editar_plazo, volver_editar_plazo, aplicar_editar_plazo) y el dato
"form" que la pantalla entrega a la plantilla. Los nombres de los campos son los
del modelo (D-200).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"      la confirmación de la modificación
  "éxito"            la modificación se realizó (CU-88 paso 6)
  "no tiene acceso"  falta el permiso de modificar
  "no existe"        el descuento no existe, está dado de baja o no es por plazo
  "no se pudo"       falla inesperada
El nombre del descuento aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de modificar se quita ese permiso de
    la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

import html
import re
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorPlazo, Descuento
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_FORMULARIO = "descuentos:editar_plazo"
URL_GUARDAR = "descuentos:confirmar_editar_plazo"  # "Guardar": pide la confirmación
URL_CANCELAR = "descuentos:volver_editar_plazo"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "descuentos:aplicar_editar_plazo"  # "Confirmar": guarda
URL_DESCUENTOS = "descuentos:descuentos"


# ---------------------------------------------------------------------------- ayudas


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
    enviados = {"nombre_desc": "Verano 2027", "porcentaje_desc": "25"}
    enviados.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return enviados


def sin_cambios(descuento):
    """El descuento conserva sus datos, en la base."""
    descuento.refresh_from_db()
    return (descuento.nombre_desc, descuento.porcentaje_desc) == ("Verano", 20)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de modificarlos."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-88)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_modificar(usuario):
    """El empleado conserva el permiso de ver los descuentos, pero no el de modificar."""
    usuario.roles.set([rol_sin_permiso("descuentos.modificar_descuento_plazo")])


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
# 7. ACCESO A LA MODIFICACIÓN — CU-88 (precondición), D-198
# ############################################################################


class TestAccesoModificarPlazo:
    @pytest.mark.parametrize(
        "nombre_url", [URL_FORMULARIO, URL_GUARDAR, URL_CANCELAR, URL_CONFIRMAR]
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, desc_plazo, nombre_url):
        """[CP-386]"""
        metodo = client.get if nombre_url == URL_FORMULARIO else client.post
        respuesta = metodo(url(nombre_url, desc_plazo.pk))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_modificar_segun_el_permiso(self, request, cliente, desc_plazo, con_permiso):
        """[CP-387]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_modificar")

        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "plazo"}))

        assert (url(URL_FORMULARIO, desc_plazo.pk) in contenido) is con_permiso

    def test_sin_el_permiso_de_modificar(
        self, cliente, desc_plazo, sin_permiso_de_modificar, anuncios
    ):
        """[CP-388]"""
        respuestas = [
            abrir(cliente, desc_plazo.pk),
            enviar(cliente, URL_GUARDAR, desc_plazo.pk, datos()),
            enviar(cliente, URL_CANCELAR, desc_plazo.pk, datos()),
            enviar(cliente, URL_CONFIRMAR, desc_plazo.pk, datos()),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert sin_cambios(desc_plazo)
        assert anuncios == []


# ############################################################################
# 8. MODIFICACIÓN DE DESCUENTO POR PLAZO (PANTALLA) — CU-88, CO-98, CO-99,
#    D-196, D-197, D-199
# ############################################################################


class TestModificarPlazo:
    def test_formulario_con_sus_datos_actuales(self, cliente, desc_plazo):
        """[CP-389]"""
        respuesta = abrir(cliente, desc_plazo.pk)

        form = respuesta.context["form"]
        assert set(form.fields) == {"nombre_desc", "porcentaje_desc"}
        assert form["nombre_desc"].value() == "Verano"
        assert str(form["porcentaje_desc"].value()) == "20"
        # Lo que no se modifica, como información.
        contenido = pagina(respuesta)
        for dato in ("01/01", "31/03", "1 producto"):
            assert dato in contenido, dato

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "por_expiracion"])
    @pytest.mark.parametrize("nombre_url", [URL_FORMULARIO, URL_GUARDAR, URL_CONFIRMAR])
    def test_descuento_que_no_se_puede_modificar(
        self, cliente, desc_plazo, desc_expiracion, anuncios, caso, nombre_url
    ):
        """[CP-390]"""
        if caso == "dado_de_baja":
            Descuento.objects.filter(pk=desc_plazo.pk).update(baja=True)
            pk = desc_plazo.pk
        elif caso == "por_expiracion":
            pk = desc_expiracion.pk
        else:
            pk = 999999

        if nombre_url == URL_FORMULARIO:
            respuesta = abrir(cliente, pk)
        else:
            respuesta = enviar(cliente, nombre_url, pk, datos())

        assert "no existe" in pagina(respuesta)
        assert sin_cambios(desc_plazo)
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.nombre_desc == "Vencimiento latex"
        assert anuncios == []

    def test_guardar_pide_confirmacion_sin_modificar(self, cliente, desc_plazo, anuncios):
        """[CP-391]"""
        contenido = pagina(enviar(cliente, URL_GUARDAR, desc_plazo.pk, datos()))

        assert "está seguro" in contenido
        assert "&quot;verano&quot;" in contenido  # el descuento que se modifica
        assert sin_cambios(desc_plazo)
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_los_cambios(self, cliente, desc_plazo, anuncios):
        """[CP-392]"""
        respuesta = enviar(cliente, URL_CANCELAR, desc_plazo.pk, datos())

        form = respuesta.context["form"]
        assert form["nombre_desc"].value() == "Verano 2027"
        assert str(form["porcentaje_desc"].value()) == "25"
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_plazo)
        assert anuncios == []

    def test_confirmar_modifica_el_descuento(self, cliente, usuario, desc_plazo, paquete, anuncios):
        """[CP-393]"""
        enviados = datos(dia_inicio="5", mes_finalizacion="6")  # no se modifican: se ignoran

        respuesta = enviar(cliente, URL_CONFIRMAR, desc_plazo.pk, enviados)

        # La pantalla de descuentos se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        desc_plazo.refresh_from_db()
        assert (desc_plazo.nombre_desc, desc_plazo.porcentaje_desc) == ("Verano 2027", 25)
        # Lo demás no cambia: fechas, productos y estado.
        assert (desc_plazo.dia_inicio, desc_plazo.mes_inicio) == (1, 1)
        assert (desc_plazo.dia_finalizacion, desc_plazo.mes_finalizacion) == (31, 3)
        assert {p.pk for p in desc_plazo.productos.all()} == {paquete.pk}
        assert desc_plazo.estado_desc == Descuento.EstadoDescuento.ACTIVO
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de descuento por plazo",
                "detalle": "Verano 2027",
                "exito": True,
                "error": None,
            }
        ]
        # Al recargarse, el mensaje (con el nombre nuevo) aparece arriba de la lista.
        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS)))
        mensaje = "descuento &quot;verano 2027&quot; modificado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-descuentos"')

    def test_un_descuento_inactivo_se_modifica_y_sigue_inactivo(self, cliente, desc_plazo):
        """[CP-394]"""
        desc_plazo.desactivar()

        enviar(cliente, URL_CONFIRMAR, desc_plazo.pk, datos())

        desc_plazo.refresh_from_db()
        assert desc_plazo.nombre_desc == "Verano 2027"
        assert desc_plazo.estado_desc == Descuento.EstadoDescuento.INACTIVO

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
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, desc_plazo, anuncios, cambios, campo
    ):
        """[CP-395]"""
        respuesta = enviar(cliente, URL_GUARDAR, desc_plazo.pk, datos(**cambios))

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_plazo)
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, nombre, porcentaje",
        [
            ({"porcentaje_desc": "1"}, "Verano 2027", 1),
            ({"porcentaje_desc": "99"}, "Verano 2027", 99),
            ({"nombre_desc": "x" * 50}, "x" * 50, 25),
        ],
    )
    def test_valores_limite_validos(self, cliente, desc_plazo, cambios, nombre, porcentaje):
        """[CP-396]"""
        enviados = datos(**cambios)

        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, desc_plazo.pk, enviados))
        enviar(cliente, URL_CONFIRMAR, desc_plazo.pk, enviados)

        desc_plazo.refresh_from_db()
        assert (desc_plazo.nombre_desc, desc_plazo.porcentaje_desc) == (nombre, porcentaje)

    def test_falla_inesperada_al_modificar(self, cliente, usuario, desc_plazo, anuncios):
        """[CP-397]"""
        with patch.object(DescPorPlazo, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_CONFIRMAR, desc_plazo.pk, datos())

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert sin_cambios(desc_plazo)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de descuento por plazo",
                "detalle": "Verano 2027",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS)))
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


class TestDatosControladosModificarPlazo:
    def test_cancelar_con_los_datos_validados(self, cliente, desc_plazo, anuncios):
        """[CP-811] paso 1"""
        enviados = datos(nombre_desc=" Verano 2027 ", porcentaje_desc="025")

        respuesta = enviar(cliente, URL_CANCELAR, desc_plazo.pk, enviados)

        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre_desc"].value() == "Verano 2027"
        assert str(form["porcentaje_desc"].value()) == "25"
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_plazo)
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, campo",
        [({"porcentaje_desc": "100"}, "porcentaje_desc"), ({"nombre_desc": None}, "nombre_desc")],
        ids=["porcentaje_100", "nombre_vacio"],
    )
    def test_cancelar_con_datos_alterados(self, cliente, desc_plazo, anuncios, cambios, campo):
        """[CP-811] paso 2"""
        respuesta = enviar(cliente, URL_CANCELAR, desc_plazo.pk, datos(**cambios))

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        assert sin_cambios(desc_plazo)
        assert anuncios == []

    def test_la_confirmacion_lleva_los_datos_validados(self, cliente, desc_plazo, anuncios):
        """[CP-814] paso 1"""
        enviados = datos(nombre_desc=" Verano 2027 ", porcentaje_desc="025")

        respuesta = enviar(cliente, URL_GUARDAR, desc_plazo.pk, enviados)

        assert "está seguro" in pagina(respuesta)
        assert ocultos(respuesta) == {"nombre_desc": ["Verano 2027"], "porcentaje_desc": ["25"]}
        assert sin_cambios(desc_plazo)
        assert anuncios == []


# ############################################################################
# 25. CAJA BLANCA DE LA MODIFICACIÓN POR PLAZO — D-914, D-915
# ############################################################################


class TestCajaBlancaModificarPlazo:
    def test_al_confirmar_el_descuento_se_dio_de_baja(self, cliente, desc_plazo, anuncios):
        """[CP-1641]"""
        modificar = DescPorPlazo.modificar

        def con_una_baja_en_el_medio(descuento, *args, **kwargs):
            # Entre el control de la pantalla y el guardado, otro usuario lo da de baja.
            DescPorPlazo.objects.get(pk=descuento.pk).dar_baja()
            return modificar(descuento, *args, **kwargs)

        with patch.object(DescPorPlazo, "modificar", con_una_baja_en_el_medio):
            respuesta = enviar(cliente, URL_CONFIRMAR, desc_plazo.pk, datos())

        assert "HX-Refresh" not in respuesta.headers
        assert respuesta.context["form"].non_field_errors() == ["El descuento está dado de baja."]
        desc_plazo.refresh_from_db()
        assert desc_plazo.baja is True
        assert sin_cambios(desc_plazo)
        assert anuncios == []

    def test_al_confirmar_un_dato_invalido(self, cliente, desc_plazo, anuncios):
        """[CP-1648]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, desc_plazo.pk, datos(porcentaje_desc="100"))

        assert "HX-Refresh" not in respuesta.headers
        assert "porcentaje_desc" in errores(respuesta)
        desc_plazo.refresh_from_db()
        assert sin_cambios(desc_plazo)
        assert anuncios == []
