"""
Recorrido de CU-118 (paso 8 de notificaciones) — Gestión Gama.

El caso de uso de principio a fin, por las pantallas reales, como en los demás
módulos (Extras/Casos_recorrido_por_CU.md): el punto, la lista con sus filtros,
abrir una notificación que pasa a leída, y la pestaña "Gestión" del gerente. No
compara los textos palabra por palabra: eso lo cubren las pruebas del panel.

Fuentes: CU-118 y las decisiones del autor D-1277 y D-1278
(docs/Notificaciones/pruebas/PRUEBAS_notificaciones_admin_y_recorridos.md), con
D-1244 a D-1253.
"""

import re
from datetime import datetime

import pytest
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.notificaciones.models import Notificacion, UsuarioNotificacion
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

pytestmark = pytest.mark.django_db

HX = {"HTTP_HX_REQUEST": "true"}


def momento(dia, mes, hora, minuto=0):
    """Fecha y hora de 2026, en la hora de Argentina."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto))


def lista(client, filtro):
    return client.get(reverse("notificaciones:lista"), {"filtro": filtro}, **HX).content.decode()


def punto(client):
    return client.get(reverse("notificaciones:punto"), **HX).content.decode()


def pendientes(contenido):
    return int(re.search(r'data-pendientes="(\d+)"', contenido).group(1))


def gestion(contenido):
    encontrado = re.search(
        r'<button\b[^>]*data-filtro="gestion"[^>]*>(.*?)</button>', contenido, re.S
    )
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", encontrado.group(1))).strip()


def items(contenido):
    """(número del destinatario, leída), en el orden de la lista."""
    return [
        (int(numero), "sin-leer" not in clases.split())
        for clases, numero in re.findall(
            r'<li\b[^>]*class="([^"]*\bnotif-item\b[^"]*)"[^>]*\bid="notif-(\d+)"', contenido
        )
    ]


def copia(usuario, notificacion, canal="Personal"):
    return UsuarioNotificacion.objects.get(notificacion=notificacion, usuario=usuario, canal=canal)


@pytest.fixture
def datos(db):
    """La gerente, Martín y las notificaciones 1 a 3 de la sección 1 del documento."""
    gerente = crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )
    martin = crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
    )
    filas = [
        (momento(22, 11, 10), "Alta de producto", martin, True,
         [(martin, "Personal", True), (gerente, "Gestión", False)]),
        (momento(23, 11, 0, 5), "Vencimiento de lotes", None, True,
         [(martin, "Personal", False), (gerente, "Personal", False), (gerente, "Gestión", False)]),
        (momento(23, 11, 9), "Llegada de pedido", martin, False,
         [(martin, "Personal", False), (gerente, "Gestión", False)]),
    ]  # fmt: skip
    notificaciones = {}
    for numero, (cuando, operacion, usuario, exito, copias) in enumerate(filas, 1):
        notificacion = Notificacion.objects.create(
            mensaje=f"{operacion}: notificación {numero}.",
            operacion=operacion,
            usuario=usuario,
            nombre_usuario="Sistema" if usuario is None else "Martín Sosa",
            exito=exito,
            fecha_hora=cuando,
        )
        for destinatario, canal, leida in copias:
            UsuarioNotificacion.objects.create(
                notificacion=notificacion, usuario=destinatario, canal=canal, leida=leida
            )
        notificaciones[numero] = notificacion
    return {"gerente": gerente, "martin": martin, **notificaciones}


class TestRecorrido:
    def test_cu118_consultar_notificaciones(self, client, datos):
        """[CP-2245]"""
        martin, gerente = datos["martin"], datos["gerente"]
        de_martin = {n: copia(martin, datos[n]).pk for n in (1, 2, 3)}

        with freeze_time(momento(23, 11, 12)):
            # 1. Martín carga el inventario: tiene el panel y el punto con 2.
            client.force_login(martin)
            pantalla = client.get(reverse("inventario:inventario")).content.decode()
            assert 'id="panel-notificaciones"' in pantalla
            assert pendientes(punto(client)) == 2

            # 2. Abre el panel: las tres, de la más reciente a la más antigua.
            assert items(lista(client, "todas")) == [
                (de_martin[3], False),
                (de_martin[2], False),
                (de_martin[1], True),
            ]

            # 3. Leídas y no leídas.
            assert items(lista(client, "leidas")) == [(de_martin[1], True)]
            assert items(lista(client, "no_leidas")) == [
                (de_martin[3], False),
                (de_martin[2], False),
            ]

            # 4. Abre la 3: su ventana, queda leída y el punto baja a 1.
            ventana = client.post(
                reverse("notificaciones:abrir", args=[de_martin[3]]), **HX
            ).content.decode()
            assert "notif-ventana" in ventana
            assert "Llegada de pedido: notificación 3." in ventana
            assert copia(martin, datos[3]).leida
            assert pendientes(ventana) == 1

            # 5. "No leídas": solo la 2.
            assert items(lista(client, "no_leidas")) == [(de_martin[2], False)]

            # 6. La gerente: su punto, "Gestión (3)" y la pestaña con las tres.
            client.force_login(gerente)
            client.get(reverse("inventario:inventario"))
            del_gerente = punto(client)
            assert pendientes(del_gerente) == 1
            assert gestion(del_gerente) == "Gestión (3)"
            en_gestion = {n: copia(gerente, datos[n], "Gestión").pk for n in (1, 2, 3)}
            assert [numero for numero, _ in items(lista(client, "gestion"))] == [
                en_gestion[3],
                en_gestion[2],
                en_gestion[1],
            ]

            # 7. Abre la 1 desde "Gestión": queda leída y pasa a "Gestión (2)".
            respuesta = client.post(
                reverse("notificaciones:abrir", args=[en_gestion[1]]), **HX
            ).content.decode()
            assert copia(gerente, datos[1], "Gestión").leida
            assert gestion(respuesta) == "Gestión (2)"
