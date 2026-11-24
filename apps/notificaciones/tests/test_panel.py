"""
Pruebas del panel de notificaciones (paso 2 de notificaciones) — Gestión Gama.

Pruebas de integración: piden el panel con el cliente de pruebas de Django,
como lo haría el navegador (la lista de cada pestaña, "Ver más", la ventana de
cada notificación y el punto, como los pide HTMX), y verifican lo que recibe
cada usuario. Las notificaciones y sus destinatarios se guardan directamente en
la base; la hora del sistema se fija en el 23/11/2026 a las 12:00.

Fuentes: CU-118, RNF-10 y las decisiones del autor D-1244 a D-1254
(docs/Notificaciones/pruebas/PRUEBAS_notificaciones_panel.md), con D-1240.

Los nombres nuevos: las direcciones notificaciones:lista (la lista de una
pestaña, con el parámetro filtro: "todas", "leidas", "no_leidas" o "gestion"),
notificaciones:abrir (abre la notificación de un destinatario, por su número)
y notificaciones:punto (el punto de aviso y el número de "Gestión"); en el
panel, cada notificación es un "notif-item" con el id "notif-<número del
destinatario>", su mensaje en "notif-texto" y su fecha en "notif-fecha" (sin
leer, con la clase "sin-leer"); el botón "Ver más" lleva la clase
"notif-ver-mas" y su dirección en hx-get; la ventana lleva la clase
"notif-ventana" (sin otros div adentro); el punto es el atributo
data-pendientes del punto que está dentro del botón "btn-notificaciones"; y la
pestaña "Gestión", el botón con data-filtro="gestion".
"""

import html
import re
from datetime import datetime, timedelta

import pytest
from django.conf import settings
from django.contrib.sessions.models import Session
from django.shortcuts import resolve_url
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.notificaciones.models import Notificacion, UsuarioNotificacion
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

pytestmark = pytest.mark.django_db

SIN_NOTIFICACIONES = "No hay notificaciones para mostrar."


# ---------------------------------------------------------------------------- ayudas


def momento(dia, mes, hora, minuto=0):
    """Fecha y hora de 2026, en la hora de Argentina."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto))


AHORA = momento(23, 11, 12)


def notificar(cuando, operacion, mensaje, destinatarios):
    """
    Guarda la notificación, causada por el sistema, con sus destinatarios:
    (usuario, canal, leída).
    """
    notificacion = Notificacion.objects.create(
        mensaje=mensaje,
        operacion=operacion,
        usuario=None,
        nombre_usuario="Sistema",
        exito=True,
        fecha_hora=cuando,
    )
    for usuario, canal, leida in destinatarios:
        UsuarioNotificacion.objects.create(
            notificacion=notificacion, usuario=usuario, canal=canal, leida=leida
        )
    return notificacion


def varias(usuario, cantidad, hasta, canal="Personal", leida=lambda i: False):
    """
    Guarda esa cantidad de notificaciones para el usuario, una por hora hasta
    esa fecha y hora; la i-ésima (0, la más reciente) leída según leida(i).
    Devuelve sus mensajes, de la más reciente a la más antigua.
    """
    mensajes = []
    for i in range(cantidad):
        mensaje = f"Se dio de alta el producto TOR{i + 1:03d} (caja de tornillos)."
        notificar(
            hasta - timedelta(hours=i),
            "Alta de producto",
            mensaje,
            [(usuario, canal, leida(i))],
        )
        mensajes.append(mensaje)
    return mensajes


def copia(usuario, notificacion, canal="Personal"):
    """El destinatario: la notificación como le llegó al usuario por ese canal."""
    return UsuarioNotificacion.objects.get(notificacion=notificacion, usuario=usuario, canal=canal)


def lista(client, filtro=None):
    """La lista de una pestaña, como la pide HTMX (sin filtro, la de "Todas")."""
    datos = {"filtro": filtro} if filtro else {}
    return client.get(reverse("notificaciones:lista"), datos, HTTP_HX_REQUEST="true")


def mas(client, contenido):
    """Toca "Ver más": pide la dirección del botón."""
    return client.get(ver_mas(contenido), HTTP_HX_REQUEST="true")


def abrir(client, destinatario):
    """Abre la notificación del destinatario, como lo hace el clic (POST)."""
    return client.post(
        reverse("notificaciones:abrir", args=[destinatario.pk]), HTTP_HX_REQUEST="true"
    )


def punto(client):
    """La consulta del punto, como la hace HTMX."""
    return client.get(reverse("notificaciones:punto"), HTTP_HX_REQUEST="true")


def texto(respuesta):
    return respuesta.content.decode()


def limpio(fragmento):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragmento))).strip()


def atributo(etiqueta, nombre):
    encontrado = re.search(rf'\b{nombre}="([^"]*)"', etiqueta)
    return html.unescape(encontrado.group(1)) if encontrado else None


def items(contenido):
    """Las notificaciones de la lista: (mensaje, fecha, leída), en su orden."""
    resultado = []
    for atributos, cuerpo in re.findall(r"<li\b([^>]*)>(.*?)</li>", contenido, re.S):
        clases = atributo(atributos, "class") or ""
        if "notif-item" not in clases.split():
            continue
        mensaje = re.search(r'class="notif-texto"[^>]*>(.*?)</', cuerpo, re.S)
        fecha = re.search(r'class="notif-fecha"[^>]*>(.*?)</', cuerpo, re.S)
        resultado.append(
            (limpio(mensaje.group(1)), limpio(fecha.group(1)), "sin-leer" not in clases.split())
        )
    return resultado


def mensajes(contenido):
    return [mensaje for mensaje, _, _ in items(contenido)]


def item(contenido, destinatario):
    """La etiqueta de apertura de la notificación del destinatario en la lista, o None."""
    encontrado = re.search(rf'<li\b[^>]*\bid="notif-{destinatario.pk}"[^>]*>', contenido)
    return encontrado.group(0) if encontrado else None


def boton_ver_mas(contenido):
    """La etiqueta del botón "Ver más", o None si no está."""
    for etiqueta in re.findall(r"<[a-z]+\b[^>]*>", contenido):
        if "notif-ver-mas" in (atributo(etiqueta, "class") or "").split():
            return etiqueta
    return None


def ver_mas(contenido):
    """La dirección del botón "Ver más", o None si no está."""
    etiqueta = boton_ver_mas(contenido)
    return atributo(etiqueta, "hx-get") if etiqueta else None


def sin_carga(etiqueta):
    """Si el pedido de ese elemento no muestra la pantalla de carga (D-1280)."""
    return re.search(r"\sdata-sin-carga(?=[\s>=])", etiqueta) is not None


def ventana(contenido):
    """El texto de la ventana de la notificación, o None si no está."""
    encontrado = re.search(
        r'<div\b[^>]*class="[^"]*\bnotif-ventana\b[^"]*"[^>]*>(.*?)</div>', contenido, re.S
    )
    return limpio(encontrado.group(1)) if encontrado else None


def pendientes(contenido):
    """El número del punto (data-pendientes), o None si no está."""
    encontrado = re.search(r'data-pendientes="(\d+)"', contenido)
    return int(encontrado.group(1)) if encontrado else None


def gestion(contenido):
    """El rótulo de la pestaña "Gestión", o None si no está."""
    encontrado = re.search(
        r'<button\b[^>]*data-filtro="gestion"[^>]*>(.*?)</button>', contenido, re.S
    )
    return limpio(encontrado.group(1)) if encontrado else None


def pestanas(contenido):
    """Las pestañas del panel: (rótulo, dirección que piden)."""
    return [
        (limpio(cuerpo), atributo(etiqueta, "hx-get"))
        for etiqueta, cuerpo in re.findall(
            r'(<button\b[^>]*class="[^"]*\bnotif-pestana\b[^"]*"[^>]*>)(.*?)</button>',
            contenido,
            re.S,
        )
    ]


def direccion_de_lista(filtro):
    return f"{reverse('notificaciones:lista')}?filtro={filtro}"


def vence(client):
    """Cuándo vence la sesión del cliente."""
    return Session.objects.get(session_key=client.session.session_key).expire_date


# ---------------------------------------------------------------------------- datos


@pytest.fixture
def reloj():
    """La hora del sistema: el 23/11/2026 a las 12:00 (se puede mover)."""
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez (gerente@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def martin(db):
    """El empleado Martín Sosa (martin@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
    )


@pytest.fixture
def ana(db):
    """La empleada Ana Ruiz (ana@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Ana",
        apellido_usuario="Ruiz",
        correo_usuario="ana@gama.com",
    )


ALTA = 'Martín Sosa dio de alta el producto TOR001 "Caja de tornillos 6x40".'
PEDIDO = (
    "Llegó el pedido PED-00000044 del proveedor Bulonera Central: se sumaron 120 "
    "unidades al stock de 3 productos."
)
FALLA = 'No se pudo modificar el producto CLA002 "Clavo 2 pulgadas a granel".'
CLIENTE = "Ana Ruiz dio de alta al cliente Jorge Benítez."


@pytest.fixture
def cuatro(reloj, gerente, martin, ana):
    """Las notificaciones 1 a 4 de la sección 1 del documento."""
    return {
        1: notificar(
            momento(1, 11, 9, 14),
            "Alta de producto",
            ALTA,
            [(martin, "Personal", True), (gerente, "Gestión", True)],
        ),
        2: notificar(
            momento(22, 11, 17, 2),
            "Llegada de pedido",
            PEDIDO,
            [
                (martin, "Personal", False),
                (ana, "Personal", False),
                (gerente, "Personal", False),
                (gerente, "Gestión", False),
            ],
        ),
        3: notificar(
            momento(23, 11, 9, 14),
            "Modificación de producto",
            FALLA,
            [(martin, "Personal", False), (gerente, "Gestión", False)],
        ),
        4: notificar(
            momento(23, 11, 11, 30),
            "Alta de cliente",
            CLIENTE,
            [(ana, "Personal", False), (gerente, "Gestión", False)],
        ),
    }


# ############################################################################
# 1. LA LISTA — D-1244, D-1246
# ############################################################################


class TestLaLista:
    def test_las_notificaciones_del_usuario(self, client, cuatro, gerente, martin, ana):
        """[CP-2205]"""
        # Paso 1: Martín, pestaña "Todas" (la que se pide al abrir el panel).
        client.force_login(martin)
        assert items(texto(lista(client))) == [
            (FALLA, "Hoy, 09:14", False),
            (PEDIDO, "Ayer, 17:02", False),
            (ALTA, "01/11/2026 09:14", True),
        ]
        assert items(texto(lista(client, "todas"))) == items(texto(lista(client)))

        # Paso 2: Ana, solo las suyas.
        client.force_login(ana)
        assert items(texto(lista(client))) == [
            (CLIENTE, "Hoy, 11:30", False),
            (PEDIDO, "Ayer, 17:02", False),
        ]

        # Paso 3: la gerente; las de "Gestión" no van entre las personales.
        client.force_login(gerente)
        assert items(texto(lista(client))) == [(PEDIDO, "Ayer, 17:02", False)]

        # Abrir el panel no marca ninguna como leída.
        assert UsuarioNotificacion.objects.filter(leida=True).count() == 2

    def test_el_panel_sin_notificaciones(self, client, cuatro, ana):
        """[CP-2206]"""
        client.force_login(ana)
        contenido = texto(lista(client, "leidas"))

        assert items(contenido) == []
        assert SIN_NOTIFICACIONES in contenido
        assert ver_mas(contenido) is None

    def test_las_notificaciones_de_otro_usuario(self, client, cuatro, gerente, martin, ana):
        """[CP-2207]"""
        client.force_login(ana)
        respuesta = abrir(client, copia(martin, cuatro[3]))

        assert respuesta.status_code == 404
        assert FALLA not in texto(respuesta)
        assert not copia(martin, cuatro[3]).leida
        assert not copia(gerente, cuatro[3], "Gestión").leida


# ############################################################################
# 2. LOS FILTROS Y "VER MÁS" — D-1247, D-1248
# ############################################################################


class TestLosFiltros:
    def test_leidas_y_no_leidas(self, client, reloj, martin):
        """[CP-2208]"""
        todas = varias(martin, 80, momento(23, 11, 11), leida=lambda i: i < 60)
        client.force_login(martin)

        # Paso 1: "No leídas" trae las 20 sin leer, aunque sean las más viejas.
        contenido = texto(lista(client, "no_leidas"))
        assert mensajes(contenido) == todas[60:]
        assert all(not leida for _, _, leida in items(contenido))
        assert ver_mas(contenido) is None

        # Paso 2: "Leídas", las 50 más recientes de las leídas.
        contenido = texto(lista(client, "leidas"))
        assert mensajes(contenido) == todas[:50]
        assert all(leida for _, _, leida in items(contenido))
        assert ver_mas(contenido) is not None

        # Paso 3: "Todas", las 50 más recientes.
        contenido = texto(lista(client, "todas"))
        assert mensajes(contenido) == todas[:50]
        assert ver_mas(contenido) is not None

    def test_ver_mas(self, client, reloj, martin, ana):
        """[CP-2209]"""
        de_martin = varias(martin, 120, momento(23, 11, 11))
        varias(ana, 50, momento(23, 11, 11))
        client.force_login(martin)

        # Paso 1: las 50 más recientes.
        primera = texto(lista(client))
        assert mensajes(primera) == de_martin[:50]

        # Paso 2: las 50 siguientes.
        segunda = texto(mas(client, primera))
        assert mensajes(segunda) == de_martin[50:100]

        # Paso 3: las 20 restantes, sin "Ver más".
        tercera = texto(mas(client, segunda))
        assert mensajes(tercera) == de_martin[100:]
        assert ver_mas(tercera) is None
        # "Ver más" no muestra la pantalla de carga (D-1280).
        assert sin_carga(boton_ver_mas(primera))
        assert sin_carga(boton_ver_mas(segunda))

        # Paso 4: Ana, 50 justas: sin "Ver más".
        client.force_login(ana)
        contenido = texto(lista(client))
        assert len(items(contenido)) == 50
        assert ver_mas(contenido) is None

    def test_ver_mas_despues_de_abrir_notificaciones(self, client, reloj, martin):
        """[CP-2210]"""
        todas = varias(martin, 70, momento(23, 11, 11))
        client.force_login(martin)

        # Paso 1: las 50 más recientes sin leer.
        primera = texto(lista(client, "no_leidas"))
        assert mensajes(primera) == todas[:50]

        # Paso 2: abre las 5 más recientes.
        for destinatario in UsuarioNotificacion.objects.filter(usuario=martin).order_by(
            "-notificacion__fecha_hora"
        )[:5]:
            assert abrir(client, destinatario).status_code == 200

        # Paso 3: "Ver más" trae las 20 restantes, ninguna salteada ni repetida.
        segunda = texto(mas(client, primera))
        assert mensajes(segunda) == todas[50:]
        assert ver_mas(segunda) is None

    def test_ver_mas_con_notificaciones_de_la_misma_hora(self, client, reloj, martin):
        """[CP-2219]"""
        for i in range(60):
            notificar(
                momento(23, 11, 11),
                "Alta de producto",
                f"Se dio de alta el producto TOR{i + 1:03d} (caja de tornillos).",
                [(martin, "Personal", False)],
            )
        client.force_login(martin)

        # Paso 1: 50 y "Ver más".
        primera = texto(lista(client))
        assert len(items(primera)) == 50
        assert ver_mas(primera) is not None

        # Paso 2: las 10 restantes, sin "Ver más".
        segunda = texto(mas(client, primera))
        assert len(items(segunda)) == 10
        assert ver_mas(segunda) is None

        # Entre las dos, las 60, cada una una sola vez.
        vistas = mensajes(primera) + mensajes(segunda)
        assert len(vistas) == 60
        assert len(set(vistas)) == 60


# ############################################################################
# 3. LA VENTANA Y LA LECTURA — D-1249
# ############################################################################


class TestLaVentana:
    def test_abrir_una_notificacion(self, client, cuatro, gerente, martin, ana):
        """[CP-2211]"""
        pedido = cuatro[2]

        # Paso 1: Martín abre la 2.
        client.force_login(martin)
        respuesta = abrir(client, copia(martin, pedido))
        contenido = texto(respuesta)
        assert respuesta.status_code == 200
        assert PEDIDO in ventana(contenido)
        assert "Llegada de pedido" not in ventana(contenido)
        assert "Ayer" not in ventana(contenido)
        assert copia(martin, pedido).leida
        assert not copia(martin, cuatro[3]).leida
        assert not copia(ana, pedido).leida
        assert not copia(gerente, pedido).leida
        assert not copia(gerente, pedido, "Gestión").leida
        # La lista y el punto se actualizan sin recargar.
        etiqueta = item(contenido, copia(martin, pedido))
        assert etiqueta is not None
        assert "sin-leer" not in (atributo(etiqueta, "class") or "").split()
        assert pendientes(contenido) == 1
        # Abrir una notificación no muestra la pantalla de carga (D-1280).
        assert sin_carga(etiqueta)
        assert sin_carga(item(texto(lista(client)), copia(martin, cuatro[3])))

        # Paso 2: abrirla de nuevo solo muestra el mensaje.
        contenido = texto(abrir(client, copia(martin, pedido)))
        assert PEDIDO in ventana(contenido)
        assert copia(martin, pedido).leida

        # Paso 3: la gerente la abre desde "Gestión"; su copia personal sigue sin leer.
        client.force_login(gerente)
        contenido = texto(abrir(client, copia(gerente, pedido, "Gestión")))
        assert PEDIDO in ventana(contenido)
        assert copia(gerente, pedido, "Gestión").leida
        assert not copia(gerente, pedido).leida
        assert gestion(contenido) == "Gestión (2)"

        # Paso 4: la abre desde sus personales.
        abrir(client, copia(gerente, pedido))
        assert copia(gerente, pedido).leida

    def test_abrir_una_notificacion_sin_post(self, client, cuatro, martin):
        """[CP-2212]"""
        client.force_login(martin)
        respuesta = client.get(
            reverse("notificaciones:abrir", args=[copia(martin, cuatro[3]).pk]),
            HTTP_HX_REQUEST="true",
        )

        assert respuesta.status_code == 405
        assert not copia(martin, cuatro[3]).leida


# ############################################################################
# 4. LA PESTAÑA "GESTIÓN" — D-1250
# ############################################################################


class TestLaPestanaGestion:
    def test_la_pestana_gestion_del_gerente(self, client, cuatro, gerente):
        """[CP-2213]"""
        client.force_login(gerente)

        # Paso 1: todas las de "Gestión", sin marcarlas como leídas.
        assert items(texto(lista(client, "gestion"))) == [
            (CLIENTE, "Hoy, 11:30", False),
            (FALLA, "Hoy, 09:14", False),
            (PEDIDO, "Ayer, 17:02", False),
            (ALTA, "01/11/2026 09:14", True),
        ]
        assert (
            UsuarioNotificacion.objects.filter(
                usuario=gerente, canal="Gestión", leida=False
            ).count()
            == 3
        )

        # Paso 2: con 60 más, "Ver más".
        nuevas = varias(gerente, 60, momento(21, 11, 23), canal="Gestión")
        primera = texto(lista(client, "gestion"))
        assert mensajes(primera) == [CLIENTE, FALLA, PEDIDO, *nuevas[:47]]
        segunda = texto(mas(client, primera))
        assert mensajes(segunda) == [*nuevas[47:], ALTA]
        assert ver_mas(segunda) is None

    def test_el_empleado_y_la_pestana_gestion(self, client, cuatro, gerente, martin):
        """[CP-2214]"""
        client.force_login(martin)

        # Paso 1: el panel no tiene la pestaña.
        assert gestion(texto(client.get(reverse("inventario:inventario")))) is None

        # Paso 2: pedirla escribiendo la dirección no trae ninguna.
        contenido = texto(lista(client, "gestion"))
        assert items(contenido) == []
        assert SIN_NOTIFICACIONES in contenido

        # Paso 3: tampoco puede abrir una por ese canal.
        respuesta = abrir(client, copia(gerente, cuatro[3], "Gestión"))
        assert respuesta.status_code == 404
        assert not copia(gerente, cuatro[3], "Gestión").leida


# ############################################################################
# 5. EL PUNTO Y LA SESIÓN — D-1251, D-1252
# ############################################################################


class TestElPunto:
    def test_el_punto_y_el_numero_de_gestion(self, client, cuatro, gerente, martin):
        """[CP-2215]"""
        # Paso 1: Martín.
        client.force_login(martin)
        contenido = texto(punto(client))
        assert pendientes(contenido) == 2
        assert gestion(contenido) is None

        # Paso 2: la gerente.
        client.force_login(gerente)
        contenido = texto(punto(client))
        assert pendientes(contenido) == 1
        assert gestion(contenido) == "Gestión (3)"

        # Paso 3: la gerente lee la suya y las tres de "Gestión".
        abrir(client, copia(gerente, cuatro[2]))
        for numero in (2, 3, 4):
            abrir(client, copia(gerente, cuatro[numero], "Gestión"))
        contenido = texto(punto(client))
        assert pendientes(contenido) == 0
        assert gestion(contenido) == "Gestión"

        # Paso 4: Martín lee las suyas.
        client.force_login(martin)
        abrir(client, copia(martin, cuatro[2]))
        abrir(client, copia(martin, cuatro[3]))
        assert pendientes(texto(punto(client))) == 0

    def test_la_consulta_del_punto_no_renueva_la_sesion(self, client, cuatro, reloj, martin):
        """[CP-2216]"""
        client.force_login(martin)
        assert vence(client) == momento(23, 11, 14)

        # Paso 1: a las 13:00, la consulta del punto no la renueva.
        reloj.move_to(momento(23, 11, 13))
        respuesta = punto(client)
        assert respuesta.status_code == 200
        assert pendientes(texto(respuesta)) == 2
        assert vence(client) == momento(23, 11, 14)

        # Paso 2: a las 13:30, abrir el panel sí.
        reloj.move_to(momento(23, 11, 13, 30))
        assert lista(client).status_code == 200
        assert vence(client) == momento(23, 11, 15, 30)

        # Paso 3: a las 15:31, la sesión venció: la consulta lleva al inicio de sesión.
        reloj.move_to(momento(23, 11, 15, 31))
        respuesta = punto(client)
        assert respuesta["HX-Redirect"] == (f"{resolve_url(settings.LOGIN_URL)}?sesion_vencida=1")

    def test_el_panel_sin_sesion(self, client, cuatro, martin):
        """[CP-2217]"""
        inicio = resolve_url(settings.LOGIN_URL)
        pedidos = [
            client.get(reverse("notificaciones:lista")),
            *[
                client.get(reverse("notificaciones:lista"), {"filtro": filtro})
                for filtro in ("todas", "leidas", "no_leidas", "gestion")
            ],
            client.get(reverse("notificaciones:punto")),
            client.post(reverse("notificaciones:abrir", args=[copia(martin, cuatro[3]).pk])),
        ]

        for respuesta in pedidos:
            assert respuesta.status_code == 302
            assert respuesta.url.startswith(inicio)
            assert FALLA not in texto(respuesta)
        assert not copia(martin, cuatro[3]).leida


# ############################################################################
# 6. EL PANEL EN LA PÁGINA — D-1245, D-1251, D-1253
# ############################################################################


class TestElPanelEnLaPagina:
    def test_el_panel_en_la_pagina(self, client, cuatro, gerente):
        """[CP-2218]"""
        client.force_login(gerente)
        contenido = texto(client.get(reverse("inventario:inventario")))

        # Las pestañas, cada una con su lista.
        rotulos = pestanas(contenido)
        assert [rotulo for rotulo, _ in rotulos][:3] == ["Todas", "Leídas", "No leídas"]
        assert rotulos[3][0].startswith("Gestión")
        assert [direccion for _, direccion in rotulos] == [
            direccion_de_lista("todas"),
            direccion_de_lista("leidas"),
            direccion_de_lista("no_leidas"),
            direccion_de_lista("gestion"),
        ]

        # El botón consulta el punto al cargar, cada 10 segundos con la pestaña
        # a la vista y al volver a ella.
        boton = re.search(r'<button\b[^>]*id="btn-notificaciones"[^>]*>', contenido).group(0)
        assert atributo(boton, "hx-get") == reverse("notificaciones:punto")
        disparadores = atributo(boton, "hx-trigger")
        assert "load" in disparadores
        # Cada 10 segundos, con la condición de que la pestaña esté a la vista.
        assert re.search(r"every 10s\[[^\]]*visibilityState[^\]]*\]", disparadores)
        assert re.search(r"visibilitychange\[[^\]]*visibilityState[^\]]*\]", disparadores)

        # Abrir el panel pide la lista ("Todas").
        lista_del_panel = re.search(
            r'<[a-z]+\b[^>]*id="lista-notificaciones"[^>]*>', contenido
        ).group(0)
        assert atributo(lista_del_panel, "hx-get") == direccion_de_lista("todas")

        # Ni las pestañas ni la lista muestran la pantalla de carga (D-1280).
        etiquetas = re.findall(
            r'<button\b[^>]*class="[^"]*\bnotif-pestana\b[^"]*"[^>]*>', contenido
        )
        assert len(etiquetas) == 4
        assert all(sin_carga(etiqueta) for etiqueta in etiquetas)
        assert sin_carga(lista_del_panel)

        # Lo que se quitó del ejemplo.
        assert "Marcar todo como le" not in contenido
        assert "VTA-0231" not in contenido
        assert "PED-0044" not in contenido
