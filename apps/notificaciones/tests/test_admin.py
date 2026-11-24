"""
Pruebas del admin del módulo de notificaciones (paso 7 de notificaciones) — Gestión Gama.

Herramienta de respaldo durante el desarrollo, solo para ver (D-1276). Con una
sesión del admin se piden las páginas del admin, como lo haría el navegador, y
se verifica lo que se muestra y que no se pueda agregar, modificar ni borrar
nada, como en el admin de auditoría (D-1236).

Fuentes: las decisiones del autor D-1276 y D-1278
(docs/Notificaciones/pruebas/PRUEBAS_notificaciones_admin_y_recorridos.md).
"""

import re
from datetime import datetime

import pytest
from django.test import Client
from django.urls import NoReverseMatch, reverse
from django.utils import timezone

from apps.notificaciones.models import Notificacion, UsuarioNotificacion
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------- ayudas


def momento(dia, mes, hora, minuto=0):
    """Fecha y hora de 2026, en la hora de Argentina."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto))


def url(vista, *argumentos):
    return reverse(f"admin:notificaciones_notificacion_{vista}", args=argumentos)


def visible(respuesta):
    """El texto de la página, sin etiquetas y con los espacios unificados."""
    contenido = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", contenido)


def numeros(respuesta):
    """Los números de las notificaciones de la lista, en su orden."""
    cuerpo = re.search(r"<tbody>.*?</tbody>", respuesta.content.decode(), re.S)
    if cuerpo is None:
        return []
    enlaces = re.findall(r"/admin/notificaciones/notificacion/(\d+)/change/", cuerpo.group(0))
    return [int(numero) for numero in dict.fromkeys(enlaces)]


# ---------------------------------------------------------------------------- datos


@pytest.fixture
def navegador_admin(db):
    """Una sesión del admin (un superusuario, sin el rol de gerente: hay uno solo)."""
    navegador = Client()
    navegador.force_login(
        crear_usuario(correo_usuario="admin@gama.com", is_staff=True, is_superuser=True)
    )
    return navegador


@pytest.fixture
def tres(db):
    """Las notificaciones 1 a 3 de la sección 1 del documento, por número."""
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
    datos = [
        (
            momento(22, 11, 10),
            "Alta de producto",
            "Alta de producto: Caja de tornillos 6x40 (Martín Sosa).",
            martin,
            True,
            [(martin, "Personal", True), (gerente, "Gestión", False)],
        ),
        (
            momento(23, 11, 0, 5),
            "Vencimiento de lotes",
            'Vencimiento de lotes: "Latex interior 4 L": 10 unidades vencidas.',
            None,
            True,
            [
                (martin, "Personal", False),
                (gerente, "Personal", False),
                (gerente, "Gestión", False),
            ],
        ),
        (
            momento(23, 11, 9),
            "Llegada de pedido",
            "No se pudo completar: Llegada de pedido: PED-00000044 de Bulonera Central: "
            "120 unidades (Martín Sosa).",
            martin,
            False,
            [(martin, "Personal", False), (gerente, "Gestión", False)],
        ),
    ]
    notificaciones = {}
    for numero, (cuando, operacion, mensaje, usuario, exito, copias) in enumerate(datos, 1):
        notificacion = Notificacion.objects.create(
            mensaje=mensaje,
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
    return notificaciones


# ############################################################################
# EL ADMIN DE LAS NOTIFICACIONES — D-1276, D-1278
# ############################################################################


class TestElAdminDeLasNotificaciones:
    def test_las_notificaciones_en_el_admin(self, navegador_admin, tres):
        """[CP-2244]"""
        uno, dos, tres_ = tres[1].pk, tres[2].pk, tres[3].pk

        # Paso 1: las columnas y el orden, de la más reciente a la más antigua.
        la_lista = navegador_admin.get(url("changelist"))
        encabezado = visible(la_lista).lower()
        for columna in ("fecha y hora", "operación", "nombre del usuario", "salió bien"):
            assert columna in encabezado, columna
        assert numeros(la_lista) == [tres_, dos, uno]
        filas = visible(la_lista)
        for dato in ("Llegada de pedido", "Vencimiento de lotes", "Sistema", "Martín Sosa"):
            assert dato in filas, dato

        # Paso 2: los filtros, en el costado de la lista (respuesta 1171).
        costado = re.search(
            r'<search id="changelist-filter".*?</search>', la_lista.content.decode(), re.S
        ).group(0)
        for filtro in ("salió bien", "operación"):
            assert f'data-filter-title="{filtro}"' in costado, filtro
        lista = url("changelist")
        assert numeros(navegador_admin.get(lista, {"exito__exact": "0"})) == [tres_]
        assert numeros(
            navegador_admin.get(lista, {"operacion__exact": "Vencimiento de lotes"})
        ) == [dos]

        # Paso 3: la búsqueda, en el mensaje.
        assert numeros(navegador_admin.get(lista, {"q": "tornillos"})) == [uno]

        # Paso 4: la notificación 2, con sus copias, de solo lectura.
        detalle = navegador_admin.get(url("change", dos))
        contenido = detalle.content.decode()
        texto = visible(detalle)
        assert "Vencimiento de lotes" in texto and "Sistema" in texto
        assert texto.count("Martín Sosa") >= 1 and texto.count("Gabriela Gómez") >= 2
        # La columna del canal, con el de cada copia (respuesta 1172).
        assert 'class="column-canal' in contenido
        canales = re.findall(r'class="field-canal"[^>]*>\s*<p>([^<]*)</p>', contenido)
        assert sorted(canales) == ["Gestión", "Personal", "Personal"]
        for campo in ("mensaje", "operacion", "nombre_usuario", "exito"):
            assert f'name="{campo}"' not in contenido, campo
        assert "-DELETE" not in contenido
        assert "add-row" not in contenido
        assert 'name="_save"' not in contenido

        # Paso 5: no se agrega, modifica ni borra.
        assert url("add") not in la_lista.content.decode()
        assert navegador_admin.get(url("add")).status_code == 403
        assert navegador_admin.post(url("change", dos), {"mensaje": "Otro"}).status_code == 403
        assert navegador_admin.get(url("delete", dos)).status_code == 403
        assert 'value="delete_selected"' not in la_lista.content.decode()
        respuesta = navegador_admin.post(
            lista, {"action": "delete_selected", "_selected_action": [dos], "post": "yes"}
        )
        assert respuesta.status_code in (200, 302)
        assert Notificacion.objects.get(pk=dos).mensaje.startswith("Vencimiento de lotes")
        assert UsuarioNotificacion.objects.filter(notificacion_id=dos).count() == 3
        assert Notificacion.objects.count() == 3

        # Paso 6: las copias no tienen una lista propia.
        with pytest.raises(NoReverseMatch):
            reverse("admin:notificaciones_usuarionotificacion_changelist")
