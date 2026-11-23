"""
Pruebas del admin del módulo de auditoría (paso 8 de auditoría) — Gestión Gama.

Herramienta de respaldo durante el desarrollo: los logs y los reportes solo se
consultan (D-1232). Con una sesión del admin se piden las páginas del admin,
como lo haría el navegador, y se verifica lo que se muestra, que no cambie nada
y que no se anuncie nada (D-1236).

Fuentes: las decisiones del autor D-1232, D-1233 y D-1236
(docs/Auditoria/pruebas/PRUEBAS_auditoria_admin.md), como el admin de informes
(D-1123, D-1124, D-1126), con D-1131.
"""

import re
from datetime import date

import pytest
from django.test import Client
from django.urls import reverse

from apps.auditoria.models import LogAuditoria, LogReporte, ReporteAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.usuarios.tests.ayudantes import crear_usuario

from . import test_vistas_logs as pantalla
from .conftest import en_hora, guardar_reporte
from .test_vistas_logs import guardar, momento

# El empleado de la pantalla de logs; la gerente es la del conftest.
martin = pantalla.martin


# ---------------------------------------------------------------------------- ayudas


def url(modelo, vista, *argumentos):
    return reverse(f"admin:auditoria_{modelo}_{vista}", args=argumentos)


def visible(respuesta):
    """El texto de la página, sin etiquetas y con los espacios unificados."""
    contenido = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", contenido)


def numeros(respuesta):
    """Los ID de los logs de la lista, en su orden."""
    cuerpo = re.search(r"<tbody>.*?</tbody>", respuesta.content.decode(), re.S)
    if cuerpo is None:
        return []
    enlaces = re.findall(r"/admin/auditoria/logauditoria/(\d+)/change/", cuerpo.group(0))
    return [int(numero) for numero in dict.fromkeys(enlaces)]


def codigos(respuesta):
    """Los códigos de los reportes de la lista, en su orden."""
    cuerpo = re.search(r"<tbody>.*?</tbody>", respuesta.content.decode(), re.S)
    return re.findall(r"RPA-\d{8}", cuerpo.group(0)) if cuerpo else []


def sin_cambios_posibles(navegador, modelo, objeto, datos):
    """Agregar, modificar y borrar se rechazan, también con la acción "Eliminar"."""
    la_lista = navegador.get(url(modelo, "changelist")).content.decode()
    assert url(modelo, "add") not in la_lista
    assert navegador.get(url(modelo, "add")).status_code == 403
    assert navegador.post(url(modelo, "change", objeto.pk), datos).status_code == 403
    assert navegador.get(url(modelo, "delete", objeto.pk)).status_code == 403
    assert 'value="delete_selected"' not in la_lista
    respuesta = navegador.post(
        url(modelo, "changelist"),
        {"action": "delete_selected", "_selected_action": [objeto.pk], "post": "yes"},
    )
    assert respuesta.status_code in (200, 302)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def navegador_admin(db):
    """Una sesión del admin (un superusuario, sin el rol de gerente: hay uno solo)."""
    navegador = Client()
    navegador.force_login(
        crear_usuario(correo_usuario="admin@gama.com", is_staff=True, is_superuser=True)
    )
    return navegador


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def logs(gerente, martin):
    """Los logs 121, 122 y 123 de la sección 1 del documento."""
    return [
        guardar(
            121,
            momento(16, 11, 8),
            "Inicio de sesión",
            martin,
            posterior={
                "sesión": {"método": "Correo y contraseña", "dispositivo": "192.168.100.20"}
            },
        ),
        guardar(
            122,
            momento(18, 11, 10),
            "Modificación de producto",
            gerente,
            anterior={"producto": {"cod_producto": "CLV001", "precio_compra": "1000.00"}},
            posterior={"producto": {"cod_producto": "CLV001", "precio_compra": "1200.00"}},
        ),
        guardar(
            123,
            momento(19, 11, 0, 5),
            "Vencimiento de lotes",
            anterior={"producto": {"cod_producto": "LAT001", "cant_stock": "40.00"}},
            posterior={"producto": {"cod_producto": "LAT001", "cant_stock": "25.00"}},
        ),
    ]


@pytest.fixture
def reporte(gerente, logs):
    """RPA-00000001, de la gerente, del 16/11/2026 al 18/11/2026, con los logs 121 y 122."""
    return guardar_reporte(
        gerente,
        logs[:2],
        numero=1,
        fecha_hora_creacion=en_hora(23, 11, 9, 10),
        periodo_desde=date(2026, 11, 16),
        periodo_hasta=date(2026, 11, 18),
    )


# ############################################################################
# EL ADMIN DE AUDITORÍA — D-1232, D-1233, D-1236
# ############################################################################


@pytest.mark.django_db
class TestElAdminDeAuditoria:
    def test_los_logs_en_el_admin(self, navegador_admin, logs, anuncios):
        """[CP-2196]"""
        # Paso 1: las columnas y el orden, del más reciente al más viejo.
        la_lista = navegador_admin.get(url("logauditoria", "changelist"))
        encabezado = visible(la_lista).lower()
        for columna in ("id", "fecha y hora", "tipo de operación", "operación", "módulo"):
            assert columna in encabezado, columna
        assert numeros(la_lista) == [123, 122, 121]
        filas = visible(la_lista)
        for dato in ("Vencimiento de lotes", "Sistema", "Gabriela Gómez", "Martín Sosa"):
            assert dato in filas, dato

        # Paso 2: los filtros, en el costado de la lista.
        costado = re.search(
            r'<search id="changelist-filter".*?</search>', la_lista.content.decode(), re.S
        ).group(0)
        for filtro in ("tipo de operación", "módulo", "nombre del usuario"):
            assert f'data-filter-title="{filtro}"' in costado, filtro
        lista = url("logauditoria", "changelist")
        assert numeros(navegador_admin.get(lista, {"modulo__exact": "Inventario"})) == [123, 122]
        assert numeros(
            navegador_admin.get(lista, {"tipo_operacion__exact": "Inicio de sesión"})
        ) == [121]
        assert numeros(navegador_admin.get(lista, {"nombre_usuario": "Sistema"})) == [123]

        # Paso 3: la búsqueda, por el ID o la operación.
        assert numeros(navegador_admin.get(lista, {"q": "122"})) == [122]
        assert numeros(navegador_admin.get(lista, {"q": "vencimiento"})) == [123]

        # Paso 4: el detalle, de solo lectura, con sus instancias.
        detalle = navegador_admin.get(url("logauditoria", "change", 122))
        contenido = detalle.content.decode()
        for dato in (
            "Modificación de producto",
            "Inventario",
            "Gabriela Gómez",
            "1000.00",
            "1200.00",
        ):
            assert dato in visible(detalle), dato
        for campo in ("operacion", "modulo", "instancia_anterior", "instancia_posterior"):
            assert f'name="{campo}"' not in contenido, campo
        assert 'name="_save"' not in contenido

        # Paso 5: no se agrega, modifica ni borra.
        sin_cambios_posibles(
            navegador_admin, "logauditoria", logs[1], {"operacion": "Baja de producto"}
        )
        guardado = LogAuditoria.objects.get(pk=122)
        assert guardado.operacion == "Modificación de producto"
        assert LogAuditoria.objects.count() == 3
        assert anuncios == []

    def test_los_reportes_en_el_admin(self, navegador_admin, reporte, anuncios):
        """[CP-2197]"""
        # Paso 1: las columnas.
        la_lista = navegador_admin.get(url("reporteauditoria", "changelist"))
        encabezado = visible(la_lista).lower()
        for columna in (
            "código",
            "comienzo del período",
            "fin del período",
            "usuario",
            "fecha y hora de creación",
        ):
            assert columna in encabezado, columna
        assert codigos(la_lista) == ["RPA-00000001"]
        assert "Gabriela Gómez" in visible(la_lista)

        # Paso 2: la búsqueda, por el código.
        lista = url("reporteauditoria", "changelist")
        assert codigos(navegador_admin.get(lista, {"q": "0001"})) == ["RPA-00000001"]
        assert codigos(navegador_admin.get(lista, {"q": "RPA-9"})) == []

        # Paso 3: el detalle, con el archivo como texto y sus logs.
        detalle = navegador_admin.get(url("reporteauditoria", "change", reporte.pk))
        contenido = detalle.content.decode()
        texto = visible(detalle)
        assert "reportes/RPA-00000001.pdf" in texto
        assert re.search(r'<a\b[^>]*href="[^"]*RPA-00000001\.pdf"', contenido) is None
        assert "121" in texto and "Inicio de sesión" in texto
        assert "122" in texto and "Modificación de producto" in texto
        assert "Vencimiento de lotes" not in texto
        for campo in ("cod_reporte", "periodo_desde", "archivo"):
            assert f'name="{campo}"' not in contenido, campo
        assert "-DELETE" not in contenido
        assert "add-row" not in contenido
        assert 'name="_save"' not in contenido

        # Paso 4: no se agrega, modifica ni borra.
        sin_cambios_posibles(
            navegador_admin, "reporteauditoria", reporte, {"periodo_desde": "2026-11-01"}
        )
        reporte.refresh_from_db()
        assert reporte.periodo_desde == date(2026, 11, 16)
        assert ReporteAuditoria.objects.count() == 1
        assert LogReporte.objects.filter(reporte=reporte).count() == 2
        assert anuncios == []
