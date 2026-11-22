"""
Pruebas del admin del módulo de informes (paso 9 de informes) — Gestión Gama.

Herramienta de respaldo durante el desarrollo: los informes, sus ventas y sus
reservas solo se consultan (D-1123). Con una sesión del admin se piden las
páginas del admin, como lo haría el navegador, y se verifica lo que se muestra,
que no cambie nada y que no se anuncie nada (D-1126).

Fuentes: las decisiones del autor D-1123, D-1124 y D-1126
(docs/Informes/pruebas/PRUEBAS_informes_modelos.md), como el admin de pedidos
(D-1044, D-1046), con D-1049.
"""

import re
from datetime import date

import pytest
from django.test import Client
from django.urls import reverse

from apps.informes.models import InformeVenReserva, InformeVenta, InformeVenVenta
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import guardar_informe, manual
from .test_automatico import anuncios  # noqa: F401


def lista():
    return reverse("admin:informes_informeventa_changelist")


def agregar():
    return reverse("admin:informes_informeventa_add")


def detalle(informe):
    return reverse("admin:informes_informeventa_change", args=[informe.pk])


def borrar(informe):
    return reverse("admin:informes_informeventa_delete", args=[informe.pk])


def visible(respuesta):
    """El texto de la página, sin etiquetas y con los espacios unificados."""
    contenido = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", contenido)


def codigos(respuesta):
    """Los códigos de los informes de la lista, en su orden."""
    return re.findall(
        r"INF-\d{8}", re.search(r"<tbody>.*?</tbody>", respuesta.content.decode(), re.S).group(0)
    )


@pytest.fixture
def navegador_admin(db):
    """Una sesión del admin (un superusuario, sin el rol de gerente: hay uno solo)."""
    navegador = Client()
    navegador.force_login(
        crear_usuario(correo_usuario="admin@gama.com", is_staff=True, is_superuser=True)
    )
    return navegador


@pytest.fixture
def informes(gerente, ventas, reservas):
    """
    INF-00000001, automático, de octubre de 2026 (creado el 01/11/2026 a las
    00:00), con VTA-00000001, VTA-00000002, RVA-00000001 y RVA-00000002;
    INF-00000002, a pedido de la gerente, de mayo a octubre de 2026 (creado el
    20/11/2026 a las 22:05), con VTA-00000001.
    """
    primero = guardar_informe(1, ventas=ventas, reservas=reservas)
    segundo = guardar_informe(
        2,
        ventas=ventas[:1],
        **manual(gerente),
        periodo_desde=date(2026, 5, 1),
        periodo_hasta=date(2026, 10, 31),
    )
    return primero, segundo


# ############################################################################
# 4. EL ADMIN — D-1123 a D-1126
# ############################################################################


@pytest.mark.django_db
class TestElAdminDeInformes:
    def test_lo_que_no_se_hace_desde_el_admin(
        self, navegador_admin, informes, anuncios
    ):  # noqa: F811
        """[CP-2035]"""
        primero = informes[0]
        la_lista = navegador_admin.get(lista())

        # Paso 1: no se agrega.
        assert agregar() not in la_lista.content.decode()
        assert navegador_admin.get(agregar()).status_code == 403

        # Paso 2: no se modifica ni se borra (tampoco con la acción "Eliminar").
        assert (
            navegador_admin.post(detalle(primero), {"periodo_desde": "2026-09-01"}).status_code
            == 403
        )
        assert navegador_admin.get(borrar(primero)).status_code == 403
        assert 'value="delete_selected"' not in la_lista.content.decode()
        respuesta = navegador_admin.post(
            lista(), {"action": "delete_selected", "_selected_action": [primero.pk], "post": "yes"}
        )
        assert respuesta.status_code in (200, 302)

        # Paso 3: sus ventas y sus reservas se ven, sin poder agregar, modificar ni borrar.
        contenido = navegador_admin.get(detalle(primero)).content.decode()
        for codigo in ("VTA-00000001", "VTA-00000002", "RVA-00000001", "RVA-00000002"):
            assert codigo in contenido, codigo
        assert "-DELETE" not in contenido
        assert "add-row" not in contenido
        assert re.search(r'<select\b[^>]*name="[^"]*-(venta|reserva)"', contenido) is None

        primero.refresh_from_db()
        assert primero.periodo_desde == date(2026, 10, 1)
        assert InformeVenta.objects.count() == 2
        assert InformeVenVenta.objects.filter(informe=primero).count() == 2
        assert InformeVenReserva.objects.filter(informe=primero).count() == 2
        assert anuncios == []

    def test_la_lista_de_los_informes(self, navegador_admin, informes, anuncios):  # noqa: F811
        """[CP-2036]"""
        # Paso 1: las columnas y el orden, del más reciente al más viejo.
        la_lista = navegador_admin.get(lista())
        encabezado = visible(la_lista).lower()
        for columna in (
            "código",
            "automático",
            "comienzo del período",
            "fin del período",
            "usuario",
            "fecha y hora de creación",
        ):
            assert columna in encabezado, columna
        assert codigos(la_lista) == ["INF-00000002", "INF-00000001"]

        # Paso 2: la búsqueda, por el código.
        assert codigos(navegador_admin.get(lista(), {"q": "00000002"})) == ["INF-00000002"]

        # Paso 3: el filtro por si es automático, en el costado de la lista.
        costado = re.search(
            r'<search id="changelist-filter".*?</search>', la_lista.content.decode(), re.S
        ).group(0)
        assert 'data-filter-title="automático"' in costado
        assert 'href="?es_automatico__exact=1"' in costado
        assert codigos(navegador_admin.get(lista(), {"es_automatico__exact": "1"})) == [
            "INF-00000001"
        ]
        assert codigos(navegador_admin.get(lista(), {"es_automatico__exact": "0"})) == [
            "INF-00000002"
        ]
        assert anuncios == []

    def test_el_detalle_de_un_informe(self, navegador_admin, informes, anuncios):  # noqa: F811
        """[CP-2037]"""
        primero, segundo = informes

        # Paso 1: el automático, sin usuario, con el archivo como texto y sus
        # ventas y reservas.
        respuesta = navegador_admin.get(detalle(primero))
        contenido = respuesta.content.decode()
        automatico = visible(respuesta)
        for dato in (
            "INF-00000001",
            "informes/INF-00000001.pdf",
            "VTA-00000001",
            "VTA-00000002",
            "RVA-00000001",
            "RVA-00000002",
        ):
            assert dato in automatico, dato
        # El admin muestra las fechas abreviadas: "1 Oct. 2026".
        assert re.search(r"Comienzo del período: 1 Oct\. 2026", automatico)
        assert re.search(r"Fin del período: 31 Oct\. 2026", automatico)
        # Ningún enlace al archivo (respuesta 867): sería una dirección que no existe.
        assert re.search(r'<a\b[^>]*href="[^"]*INF-00000001\.pdf"', contenido) is None

        # Paso 2: el de la gerente, con su período y su venta.
        a_pedido = visible(navegador_admin.get(detalle(segundo)))
        for dato in ("INF-00000002", "Gabriela Gómez", "VTA-00000001"):
            assert dato in a_pedido, dato
        assert re.search(r"Comienzo del período: 1 May\w*\.? 2026", a_pedido)
        assert "VTA-00000002" not in a_pedido

        # Todo de solo lectura: ningún campo para editar.
        for informe in (primero, segundo):
            contenido = navegador_admin.get(detalle(informe)).content.decode()
            assert 'name="cod_informe"' not in contenido
            assert 'name="periodo_desde"' not in contenido
            assert 'name="archivo"' not in contenido
        assert anuncios == []
