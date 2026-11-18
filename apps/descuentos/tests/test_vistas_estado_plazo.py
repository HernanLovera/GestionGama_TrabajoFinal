"""
Pruebas de la activación y la desactivación de un descuento por plazo desde la
pantalla de descuentos (CU-98, CU-99) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-98, CU-99, sus DSS, los contratos CO-111 y CO-112, sus DSD, RNF-04,
RNF-10, RF-20, RF-21 y las decisiones del autor D-152, D-167 y D-201 a D-205.

Del código existente se toman solo los nombres de las URL (activar_plazo,
desactivar_plazo) (D-205).

Cada operación es un solo pedido, sin confirmación: después la pantalla se recarga
y muestra el mensaje arriba de la lista (D-201, D-204). Los mensajes se reconocen
por una frase clave, no por su texto completo (D-83):
  "activado con éxito" / "desactivado con éxito"   la operación se realizó
  "no tiene acceso"                                falta el permiso
  "no existe"                                      el descuento no existe, está
                                                   dado de baja o no es por plazo
  "ya está activo" / "ya está inactivo"            el descuento ya tenía ese estado
  "no se pudo"                                     falla inesperada
El nombre del descuento aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso se quita ese permiso de la respuesta
    provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

import re
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorPlazo, Descuento
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_ACTIVAR = "descuentos:activar_plazo"
URL_DESACTIVAR = "descuentos:desactivar_plazo"
URL_DESCUENTOS = "descuentos:descuentos"
ACTIVO = Descuento.EstadoDescuento.ACTIVO
INACTIVO = Descuento.EstadoDescuento.INACTIVO


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def url(nombre, pk):
    return reverse(nombre, args=[pk])


def pedir(cliente, nombre, pk):
    """Presiona el botón desde la pantalla (pedido de HTMX)."""
    return cliente.post(url(nombre, pk), HTTP_HX_REQUEST="true")


def pantalla_recargada(cliente):
    """La pantalla de descuentos, como queda después de la recarga."""
    return pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "plazo"}))


def mensaje_arriba_de_la_lista(contenido, frase):
    return frase in contenido and contenido.index(frase) < contenido.index('id="tabla-descuentos"')


def boton(contenido, nombre, pk):
    """La etiqueta del botón que pide esa operación para ese descuento (o None)."""
    for etiqueta in re.findall(r"<button[^>]*>", contenido):
        if url(nombre, pk) in etiqueta:
            return etiqueta
    return None


def dia_mes(fecha):
    return fecha.day, fecha.month


def estado(descuento):
    descuento.refresh_from_db()
    return descuento.estado_desc


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de activarlos o desactivarlos."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-98 y CU-99)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso(usuario):
    """El empleado puede ver los descuentos, pero no activarlos ni desactivarlos."""
    usuario.roles.set([rol_sin_permiso("descuentos.act_desac_descuento")])


@pytest.fixture
def anuncios():
    """Oyente de prueba en lugar del módulo de notificaciones (RNF-10, D-79)."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def plazo_inactivo_de_hoy(paquete):
    """Descuento por plazo "Hoy" (15 %), inactivo, cuyo plazo empieza hoy y termina mañana."""
    hoy = timezone.localdate()
    plazo = DescPorPlazo.crear(
        [paquete], "Hoy", 15, *dia_mes(hoy), *dia_mes(hoy + timedelta(days=1))
    )
    return plazo.desactivar()


# ############################################################################
# 9. ACCESO A LA ACTIVACIÓN Y LA DESACTIVACIÓN — CU-98 y CU-99 (precondición),
#    D-203
# ############################################################################


class TestAccesoEstadoPlazo:
    @pytest.mark.parametrize("nombre_url", [URL_ACTIVAR, URL_DESACTIVAR])
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, desc_plazo, nombre_url):
        """[CP-398]"""
        respuesta = client.post(url(nombre_url, desc_plazo.pk))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_botones_segun_el_permiso(self, request, cliente, desc_plazo, con_permiso):
        """[CP-399]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso")

        contenido = pantalla_recargada(cliente)

        assert (boton(contenido, URL_ACTIVAR, desc_plazo.pk) is not None) is con_permiso
        assert (boton(contenido, URL_DESACTIVAR, desc_plazo.pk) is not None) is con_permiso

    @pytest.mark.parametrize("nombre_url", [URL_ACTIVAR, URL_DESACTIVAR])
    def test_sin_el_permiso(self, cliente, desc_plazo, sin_permiso, anuncios, nombre_url):
        """[CP-400]"""
        if nombre_url == URL_ACTIVAR:
            desc_plazo.desactivar()
        anterior = estado(desc_plazo)

        respuesta = pedir(cliente, nombre_url, desc_plazo.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert mensaje_arriba_de_la_lista(pantalla_recargada(cliente), "no tiene acceso")
        assert estado(desc_plazo) == anterior
        assert anuncios == []


# ############################################################################
# 10. ACTIVACIÓN Y DESACTIVACIÓN DE DESCUENTO POR PLAZO — CU-98, CU-99, CO-111,
#     CO-112, D-201, D-202, D-204
# ############################################################################


class TestEstadoPlazo:
    @pytest.mark.parametrize("activo", [True, False])
    def test_solo_se_puede_presionar_el_boton_que_corresponde(self, cliente, desc_plazo, activo):
        """[CP-401]"""
        if not activo:
            desc_plazo.desactivar()

        contenido = pantalla_recargada(cliente)

        assert ("disabled" in boton(contenido, URL_ACTIVAR, desc_plazo.pk)) is activo
        assert ("disabled" in boton(contenido, URL_DESACTIVAR, desc_plazo.pk)) is not activo

    def test_desactivar_un_descuento_activo(self, cliente, usuario, desc_plazo, anuncios):
        """[CP-402]"""
        respuesta = pedir(cliente, URL_DESACTIVAR, desc_plazo.pk)

        # La pantalla de descuentos se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert estado(desc_plazo) == INACTIVO
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Desactivación de descuento por plazo",
                "detalle": "Verano",
                "exito": True,
                "error": None,
            }
        ]
        contenido = pantalla_recargada(cliente)
        assert mensaje_arriba_de_la_lista(
            contenido, "descuento &quot;verano&quot; desactivado con éxito"
        )

    def test_activar_un_descuento_cuyo_plazo_incluye_hoy(
        self, cliente, usuario, plazo_inactivo_de_hoy, anuncios
    ):
        """[CP-403]"""
        respuesta = pedir(cliente, URL_ACTIVAR, plazo_inactivo_de_hoy.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert estado(plazo_inactivo_de_hoy) == ACTIVO
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Activación de descuento por plazo",
                "detalle": "Hoy",
                "exito": True,
                "error": None,
            }
        ]
        contenido = pantalla_recargada(cliente)
        assert mensaje_arriba_de_la_lista(contenido, "descuento &quot;hoy&quot; activado con éxito")
        assert "comenzará a aplicarse inmediatamente" in contenido

    def test_activar_un_descuento_cuyo_plazo_todavia_no_empieza(self, cliente, paquete):
        """[CP-404]"""
        manana = timezone.localdate() + timedelta(days=1)
        plazo = DescPorPlazo.crear(
            [paquete], "Mañana", 15, *dia_mes(manana), *dia_mes(manana + timedelta(days=1))
        ).desactivar()

        pedir(cliente, URL_ACTIVAR, plazo.pk)

        assert estado(plazo) == ACTIVO
        contenido = pantalla_recargada(cliente)
        assert mensaje_arriba_de_la_lista(
            contenido, "descuento &quot;mañana&quot; activado con éxito"
        )
        assert f"comenzará a aplicarse el {manana:%d/%m}" in contenido
        assert "inmediatamente" not in contenido

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "por_expiracion"])
    @pytest.mark.parametrize("nombre_url", [URL_ACTIVAR, URL_DESACTIVAR])
    def test_descuento_que_no_existe(
        self, cliente, desc_plazo, desc_expiracion, anuncios, caso, nombre_url
    ):
        """[CP-405]"""
        if caso == "dado_de_baja":
            Descuento.objects.filter(pk=desc_plazo.pk).update(
                baja=True, estado_desc=INACTIVO if nombre_url == URL_ACTIVAR else ACTIVO
            )
            pk = desc_plazo.pk
        elif caso == "por_expiracion":
            pk = desc_expiracion.pk
        else:
            pk = 999999
        anteriores = (estado(desc_plazo), estado(desc_expiracion))

        respuesta = pedir(cliente, nombre_url, pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert mensaje_arriba_de_la_lista(pantalla_recargada(cliente), "no existe")
        assert (estado(desc_plazo), estado(desc_expiracion)) == anteriores
        assert anuncios == []

    @pytest.mark.parametrize(
        "nombre_url, estado_actual, aviso",
        [(URL_ACTIVAR, ACTIVO, "ya está activo"), (URL_DESACTIVAR, INACTIVO, "ya está inactivo")],
    )
    def test_el_descuento_ya_tiene_ese_estado(
        self, cliente, desc_plazo, anuncios, nombre_url, estado_actual, aviso
    ):
        """[CP-406]"""
        if estado_actual == INACTIVO:
            desc_plazo.desactivar()

        # Por ejemplo, desde una pantalla desactualizada (el botón estaba deshabilitado).
        respuesta = pedir(cliente, nombre_url, desc_plazo.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert mensaje_arriba_de_la_lista(pantalla_recargada(cliente), aviso)
        assert estado(desc_plazo) == estado_actual
        assert anuncios == []

    @pytest.mark.parametrize(
        "nombre_url, operacion, aviso",
        [
            (URL_ACTIVAR, "Activación de descuento por plazo", "no se pudo activar"),
            (URL_DESACTIVAR, "Desactivación de descuento por plazo", "no se pudo desactivar"),
        ],
    )
    def test_falla_inesperada(
        self, cliente, usuario, desc_plazo, anuncios, nombre_url, operacion, aviso
    ):
        """[CP-407]"""
        if nombre_url == URL_ACTIVAR:
            desc_plazo.desactivar()
        anterior = estado(desc_plazo)

        with patch.object(DescPorPlazo, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = pedir(cliente, nombre_url, desc_plazo.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert estado(desc_plazo) == anterior
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": operacion,
                "detalle": "Verano",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert mensaje_arriba_de_la_lista(pantalla_recargada(cliente), aviso)


# ############################################################################
# 25. CAJA BLANCA DE LA ACTIVACIÓN Y LA DESACTIVACIÓN — D-914, D-915
# ############################################################################


class TestCajaBlancaEstadoPlazo:
    @pytest.mark.parametrize("nombre_url", [URL_ACTIVAR, URL_DESACTIVAR])
    def test_el_descuento_se_dio_de_baja_en_ese_instante(
        self, cliente, desc_plazo, anuncios, nombre_url
    ):
        """[CP-1643]"""
        operacion = "activar" if nombre_url == URL_ACTIVAR else "desactivar"
        if operacion == "activar":
            desc_plazo.desactivar()
        original = getattr(DescPorPlazo, operacion)

        def con_una_baja_en_el_medio(descuento):
            # Entre el control de la pantalla y el guardado, otro usuario lo da de baja.
            DescPorPlazo.objects.get(pk=descuento.pk).dar_baja()
            return original(descuento)

        with patch.object(DescPorPlazo, operacion, con_una_baja_en_el_medio):
            respuesta = pedir(cliente, nombre_url, desc_plazo.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert mensaje_arriba_de_la_lista(
            pantalla_recargada(cliente), "el descuento está dado de baja."
        )
        desc_plazo.refresh_from_db()
        assert desc_plazo.baja is True
        assert anuncios == []
