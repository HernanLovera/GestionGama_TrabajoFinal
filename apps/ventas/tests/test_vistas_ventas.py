"""
Pruebas de la pantalla de ventas: acceso, pestañas, lista, filtros y búsqueda
(CU-82 a CU-86, RF-15) — Gestión Gama.

Pruebas de integración y funcionales: cada una pide la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página) y la lista de ventas que la pantalla muestra.

Fuentes: CU-78, CU-82 a CU-86, RF-15, RF-20, RF-21 y las decisiones del autor
D-351 a D-354 y D-356.

Los nombres de la URL (ventas:ventas), de los parámetros (pestana, estado,
cajero, fecha, metodo_de_pago, q, page) y de los datos que la pantalla entrega a
la plantilla (ventas, total_resultados, cajeros) se definen con estas pruebas.

Los permisos no se simulan: se usan usuarios con distintos roles. La empleada
tiene el permiso de ver las ventas; "cajero" representa un rol futuro sin ese
permiso. La reposición automática se simula (D-43).
"""

import html
import re
from datetime import date
from decimal import Decimal

import pytest
from django.urls import reverse
from freezegun import freeze_time

from apps.ventas.models import Venta

from .conftest import momento, vender

URL = "ventas:ventas"


# ---------------------------------------------------------------------------- ayudas


def pedir(navegador, **parametros):
    """La pantalla completa, como al entrar desde el menú."""
    return navegador.get(reverse(URL), parametros)


def filtrar(navegador, **parametros):
    """Solo la lista, como al filtrar o buscar desde la pantalla (pedido de HTMX)."""
    return navegador.get(reverse(URL), parametros, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    """El HTML que recibe el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def codigos(respuesta):
    """Códigos de las ventas que muestra la pantalla (la página actual), en orden."""
    return [venta.cod_venta for venta in respuesta.context["ventas"]]


TODAS = ["VTA-00000003", "VTA-00000002", "VTA-00000001"]


# ############################################################################
# 1. ACCESO A LA PANTALLA — CU-82 a CU-86 (precondición), D-351
# ############################################################################


class TestAccesoVentas:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db):
        """[CP-657]"""
        respuesta = client.get(reverse(URL))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_las_ventas(self, navegador_sin_permiso, ventas_de_pantalla):
        """[CP-658]"""
        contenido = pagina(pedir(navegador_sin_permiso))

        assert "no tiene acceso" in contenido
        assert "vta-0000000" not in contenido

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_del_menu_segun_el_permiso(self, navegador, navegador_sin_permiso, con_permiso):
        """[CP-659]"""
        usado = navegador if con_permiso else navegador_sin_permiso

        contenido = pagina(pedir(usado))

        assert ('data-etiqueta="ventas"' in contenido) is con_permiso
        assert (f'href="{reverse(URL)}"' in contenido) is con_permiso


# ############################################################################
# 2. PESTAÑAS Y BARRA SUPERIOR — D-352, D-353 (la pestaña de reservas, CP-661, está en
#    test_vistas_reservas.py)
# ############################################################################


class TestPestanasYBarra:
    @pytest.mark.parametrize("pestana", [None, "ventas", "pagos"])
    def test_la_pestana_ventas_es_la_de_inicio(self, navegador, ventas_de_pantalla, pestana):
        """[CP-660]"""
        respuesta = pedir(navegador) if pestana is None else pedir(navegador, pestana=pestana)
        contenido, visible = pagina(respuesta), texto(respuesta)

        assert f'href="{reverse(URL)}?pestana=ventas"' in contenido
        assert f'href="{reverse(URL)}?pestana=reservas"' in contenido
        assert respuesta.context["pestana"] == "ventas"
        assert "3 ventas" in visible
        assert codigos(respuesta) == TODAS

        registrar = re.search(r"<button[^>]*>(?:(?!</button>).)*registrar venta", contenido, re.S)
        historial = re.search(
            r"<button[^>]*>(?:(?!</button>).)*consultar historial de descuentos", contenido, re.S
        )
        assert registrar and historial
        assert registrar.start() < historial.start()
        assert reverse("ventas:registrar_venta") in registrar.group(0)
        assert reverse("ventas:historial_descuentos") in historial.group(0)


# ############################################################################
# 3. LISTA DE VENTAS — RF-15, CU-78, D-354
# ############################################################################


class TestListaVentas:
    def test_datos_y_orden(self, navegador, ventas_de_pantalla):
        """[CP-662]"""
        respuesta = pedir(navegador)

        assert codigos(respuesta) == TODAS
        tercera = texto(filtrar(navegador, q="VTA-00000003"))
        assert all(
            dato in tercera
            for dato in (
                "28/10/2026 09:15",
                "ana lópez",
                "$ 179,20",
                "anulada",
                "ver productos (1)",
            )
        )
        segunda = texto(filtrar(navegador, q="VTA-00000002"))
        assert all(
            dato in segunda
            for dato in (
                "27/10/2026 23:30",
                "bruno díaz",
                "$ 224,00",
                "exitosa",
                "ver productos (1)",
            )
        )
        primera = texto(filtrar(navegador, q="VTA-00000001"))
        assert all(
            dato in primera
            for dato in (
                "27/10/2026 10:30",
                "ana lópez",
                "$ 358,40",
                "exitosa",
                "ver productos (1)",
            )
        )

    def test_la_fila_desplegada(self, navegador, ventas_de_pantalla, cliente):
        """[CP-663]"""
        Venta.objects.filter(pk=ventas_de_pantalla.segunda.pk).update(cliente=cliente)

        primera = texto(filtrar(navegador, q="VTA-00000001"))
        segunda = texto(filtrar(navegador, q="VTA-00000002"))
        tercera = texto(filtrar(navegador, q="VTA-00000003"))

        assert all(
            dato in primera
            for dato in ("efectivo", "$ 158,40", "$ 0,00", "paga con billete grande")
        )
        assert "juan pérez" not in primera and "devolución" not in primera
        assert all(
            dato in segunda for dato in ("mercado pago", "$ 124,00", "sin comentario", "juan pérez")
        )
        assert "devolución" not in segunda
        assert all(
            dato in tercera
            for dato in ("efectivo", "$ 0,00", "devolución", "el cliente se arrepintió")
        )

    def test_paginacion_y_total(self, navegador, ana, productos_de_pantalla):
        """[CP-664]"""
        for minuto in range(16):
            vender(ana, [("TOR001", Decimal("1"))], momento(28, 8, minuto))

        primera, segunda = pedir(navegador), pedir(navegador, page=2)

        assert codigos(primera) == [f"VTA-{n:08d}" for n in range(16, 1, -1)]
        assert codigos(segunda) == ["VTA-00000001"]
        assert primera.context["total_resultados"] == 16
        assert "16 ventas" in texto(primera)
        for unica in (
            texto(filtrar(navegador, q="VTA-00000016")),
            texto(pedir(navegador, q="VTA-00000016")),
        ):
            assert "1 venta" in unica and "1 ventas" not in unica

    def test_sin_resultados(self, navegador, ventas_de_pantalla):
        """[CP-665]"""
        respuesta = filtrar(navegador, q="VTA-99")

        assert codigos(respuesta) == []
        assert respuesta.context["total_resultados"] == 0
        assert "0 ventas" in texto(respuesta)
        assert "no se encontraron ventas." in texto(respuesta)


# ############################################################################
# 4. FILTROS Y BÚSQUEDA — CU-82 a CU-86, D-356
# ############################################################################


class TestFiltrosVentas:
    @pytest.mark.parametrize(
        "estado, esperadas",
        [
            ("Exitosa", ["VTA-00000002", "VTA-00000001"]),
            ("Anulada", ["VTA-00000003"]),
            ("", TODAS),
        ],
    )
    def test_filtrar_por_estado(self, navegador, ventas_de_pantalla, estado, esperadas):
        """[CP-666]"""
        assert codigos(filtrar(navegador, estado=estado)) == esperadas

    def test_opciones_del_filtro_de_cajero(self, navegador, ventas_de_pantalla):
        """[CP-667] paso 1"""
        respuesta = pedir(navegador)

        assert [
            f"{cajero.nombre_usuario} {cajero.apellido_usuario}"
            for cajero in respuesta.context["cajeros"]
        ] == [
            "Ana López",
            "Bruno Díaz",
        ]
        contenido = pagina(respuesta)
        assert "ana lópez" in contenido and "bruno díaz" in contenido
        assert "carla ruiz" not in contenido

    @pytest.mark.parametrize("cajero", ["ana", "bruno", "todos"])
    def test_filtrar_por_cajero(self, navegador, ana, ventas_de_pantalla, cajero):
        """[CP-667] pasos 2 a 4"""
        elegido, esperadas = {
            "ana": (ana.pk, ["VTA-00000003", "VTA-00000001"]),
            "bruno": (ventas_de_pantalla.bruno.pk, ["VTA-00000002"]),
            "todos": ("", TODAS),
        }[cajero]

        assert codigos(filtrar(navegador, cajero=elegido)) == esperadas

    @pytest.mark.parametrize(
        "fecha, esperadas",
        [
            ("2026-10-27", ["VTA-00000002", "VTA-00000001"]),
            ("2026-10-28", ["VTA-00000003"]),
            ("2026-10-26", []),
            ("", TODAS),
        ],
    )
    def test_filtrar_por_fecha(self, navegador, ventas_de_pantalla, fecha, esperadas):
        """[CP-668]"""
        assert codigos(filtrar(navegador, fecha=fecha)) == esperadas

    @pytest.mark.parametrize(
        "metodo, esperadas",
        [
            ("Efectivo", ["VTA-00000003", "VTA-00000001"]),
            ("Mercado Pago", ["VTA-00000002"]),
            ("", TODAS),
        ],
    )
    def test_filtrar_por_metodo_de_pago(self, navegador, ventas_de_pantalla, metodo, esperadas):
        """[CP-669]"""
        assert codigos(filtrar(navegador, metodo_de_pago=metodo)) == esperadas

    @pytest.mark.parametrize(
        "buscado, esperadas",
        [("00002", ["VTA-00000002"]), ("vta-0000000", TODAS), ("  3 ", ["VTA-00000003"])],
    )
    def test_buscar_por_codigo(self, navegador, ventas_de_pantalla, buscado, esperadas):
        """[CP-670]"""
        assert codigos(filtrar(navegador, q=buscado)) == esperadas

    def test_los_filtros_se_combinan(self, navegador, ana, ventas_de_pantalla):
        """[CP-671]"""
        filtros = {"cajero": ana.pk, "metodo_de_pago": "Efectivo", "estado": "Exitosa"}

        completa = pedir(navegador, **filtros)
        con_fecha = pedir(navegador, fecha="2026-10-28", **filtros)
        parcial = filtrar(navegador, **filtros)

        assert codigos(completa) == ["VTA-00000001"]
        assert codigos(con_fecha) == []
        assert codigos(parcial) == ["VTA-00000001"]
        assert "1 venta" in texto(parcial)
        assert "<html" not in pagina(parcial) and "consultar historial" not in pagina(parcial)

    @pytest.mark.parametrize(
        "filtro",
        [
            {"cajero": "999"},
            {"cajero": "abc"},
            {"fecha": "2026-13-32"},
            {"fecha": "ayer"},
            {"estado": "pendiente"},
            {"metodo_de_pago": "Tarjeta"},
        ],
        ids=[
            "cajero_inexistente",
            "cajero_texto",
            "fecha_imposible",
            "fecha_texto",
            "estado",
            "metodo",
        ],
    )
    def test_valores_invalidos(self, navegador, ventas_de_pantalla, filtro):
        """[CP-672] paso 1"""
        respuesta = filtrar(navegador, **filtro)

        assert codigos(respuesta) == []
        assert "0 ventas" in texto(respuesta)
        assert "no se encontraron ventas." in texto(respuesta)

    def test_filtros_vacios(self, navegador, ventas_de_pantalla):
        """[CP-672] paso 2"""
        respuesta = filtrar(navegador, estado="", cajero="", fecha="", metodo_de_pago="", q="")

        assert codigos(respuesta) == TODAS


# ############################################################################
# 21. LA ANULACIÓN EN PANTALLA — D-1052, D-1053, D-1055
# ############################################################################


class TestLaAnulacionEnElDetalle:
    def test_la_anulacion_en_el_detalle_de_la_lista(self, navegador, ventas_de_pantalla):
        """[CP-1969]"""
        # Paso 1: anular VTA-00000002 con el reloj en el 28/10/2026 a las 10:00.
        with freeze_time(momento(28, 10)):
            ventas_de_pantalla.segunda.anular(
                "Mercadería defectuosa", None, fecha=date(2026, 10, 28)
            )

        # Paso 2: el detalle desplegable de cada venta.
        segunda = texto(filtrar(navegador, q="VTA-00000002"))
        tercera = texto(filtrar(navegador, q="VTA-00000003"))
        primera = texto(filtrar(navegador, q="VTA-00000001"))

        for dato in (
            "ganancia $ 124,00",
            "pérdida $ 0,00",
            "mercadería defectuosa",
            "pérdida por anulación $ 100,00",
            "fecha de anulación 28/10/2026 10:00",
        ):
            assert dato in segunda, dato
        for dato in (
            "ganancia $ 79,20",
            "pérdida $ 0,00",
            "pérdida por anulación $ 0,00",
            "fecha de anulación 28/10/2026 09:30",
        ):
            assert dato in tercera, dato
        assert "ganancia $ 158,40" in primera and "pérdida $ 0,00" in primera
        assert "pérdida por anulación" not in primera
        assert "fecha de anulación" not in primera
