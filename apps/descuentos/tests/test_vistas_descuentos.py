"""
Pruebas de la pantalla de descuentos: lista, filtro por estado y búsqueda por
nombre (CU-94, CU-95) — Gestión Gama.

Pruebas de integración y funcionales: cada una pide la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página) y la lista de descuentos que la pantalla muestra.

Fuentes: CU-94, CU-95, RNF-04, RNF-05 y las decisiones del autor D-155, D-165,
D-166 y D-182 a D-189.

Del código existente se toman solo el nombre de la URL (descuentos), los de los
parámetros (pestana, estado, q, page) y los de los datos que la pantalla entrega
a la plantilla (descuentos, total_resultados) (D-189).

Los permisos no se simulan: se usan usuarios con distintos roles. El empleado
tiene el permiso de ver los descuentos; "cajero" representa un rol futuro sin ese
permiso.
"""

import html
import re
from datetime import timedelta
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL = "descuentos:descuentos"


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, **parametros):
    """La pantalla completa, como al entrar desde el menú."""
    return cliente.get(reverse(URL), parametros)


def filtrar(cliente, **parametros):
    """Solo la tabla, como al filtrar o buscar desde la pantalla (pedido de HTMX)."""
    return cliente.get(reverse(URL), parametros, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    """El HTML que recibe el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def nombres(respuesta):
    """Nombres de los descuentos que muestra la pantalla (la página actual)."""
    return {descuento.nombre_desc for descuento in respuesta.context["descuentos"]}


def dia_mes(fecha):
    return fecha.day, fecha.month


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo. Sin contraseña: la sesión se inicia directamente."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado."""
    client.force_login(usuario)
    return client


@pytest.fixture
def cliente_sin_permiso(db):
    """Cliente con una sesión iniciada por un rol sin el permiso de ver los descuentos."""
    otro = Client()
    otro.force_login(
        crear_usuario(
            roles=[rol_sin_permiso("descuentos.ver_descuentos")], correo_usuario="cajero@gama.com"
        )
    )
    return otro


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
def descuentos(desc_plazo, paquete, otro_paquete, desc_expiracion, fraccionado_por_peso):
    """
    Descuentos de prueba (precio de venta de TOR001, TOR002 y LAT004: 2240,00; de
    CEM001F: 89,60 el kilo).

    Por plazo:
      Verano       20 %  01/01 – 31/03  activo    TOR001
      Invierno     10 %  01/06 – 31/08  inactivo  TOR001 y TOR002
      Liquidación  30 %  01/01 – 31/12  dado de baja
    Por expiración:
      Vencimiento latex   25 %  10 días  LAT004 (empaquetado)  activo: 2 lotes, uno vence en 5 días
      Vto cemento suelto  40 %   5 días  CEM001F (fraccionado) inactivo: sin lotes
      Vto cemento         30 %   5 días  CEM001 dado de baja
    """
    hoy = timezone.localdate()
    DescPorPlazo.crear([paquete, otro_paquete], "Invierno", 10, 1, 6, 31, 8).desactivar()
    DescPorPlazo.crear([paquete], "Liquidación", 30, 1, 1, 31, 12).dar_baja()
    desc_expiracion.producto.cargar_lotes(
        [(Decimal("10"), hoy + timedelta(days=5)), (Decimal("20"), hoy + timedelta(days=60))]
    )
    DescPorExpiracion.crear("Vto cemento suelto", 40, 5, fraccionado_por_peso)
    DescPorExpiracion.crear("Vto cemento", 30, 5, fraccionado_por_peso.producto_origen).dar_baja()


# ############################################################################
# 1. ACCESO A LA PANTALLA — CU-94 y CU-95 (precondición), D-182
# ############################################################################


class TestAccesoDescuentos:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db):
        """[CP-352]"""
        respuesta = client.get(reverse(URL))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_los_descuentos(self, cliente_sin_permiso, descuentos):
        """[CP-353]"""
        contenido = pagina(pedir(cliente_sin_permiso))

        assert "no tiene acceso" in contenido
        assert "verano" not in contenido and "invierno" not in contenido

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_del_menu_segun_el_permiso(self, cliente, cliente_sin_permiso, con_permiso):
        """[CP-354]"""
        cliente_usado = cliente if con_permiso else cliente_sin_permiso

        contenido = pagina(pedir(cliente_usado))

        assert ('data-etiqueta="descuentos"' in contenido) is con_permiso


# ############################################################################
# 2. LISTA DE DESCUENTOS — D-183, D-184, D-187, D-188
# ############################################################################


class TestListaDescuentos:
    @pytest.mark.parametrize("pestana", [None, "plazo", "otra"])
    def test_pestana_por_plazo(self, cliente, descuentos, pestana):
        """[CP-355]"""
        respuesta = pedir(cliente) if pestana is None else pedir(cliente, pestana=pestana)

        assert nombres(respuesta) == {"Verano", "Invierno"}
        assert respuesta.context["total_resultados"] == 2
        assert "liquidación" not in pagina(respuesta)

    def test_pestana_por_expiracion(self, cliente, descuentos):
        """[CP-356]"""
        respuesta = pedir(cliente, pestana="expiracion")

        assert nombres(respuesta) == {"Vencimiento latex", "Vto cemento suelto"}
        assert respuesta.context["total_resultados"] == 2  # sin "Vto cemento", dado de baja

    def test_datos_de_cada_descuento_por_plazo(self, cliente, descuentos):
        """[CP-357]"""
        verano = texto(filtrar(cliente, q="Verano"))
        invierno = texto(filtrar(cliente, q="Invierno"))

        for dato in ("verano", "20%", "01/01", "31/03", "activo", "ver (1)"):
            assert dato in verano, dato
        for dato in ("invierno", "10%", "01/06", "31/08", "inactivo", "ver (2)"):
            assert dato in invierno, dato

    def test_datos_de_cada_descuento_por_expiracion(self, cliente, descuentos):
        """[CP-358]"""
        latex = texto(filtrar(cliente, pestana="expiracion", q="latex"))
        cemento = texto(filtrar(cliente, pestana="expiracion", q="cemento"))

        for dato in (
            "vencimiento latex",
            "25%",
            "10 días",
            "$ 2.240,00",  # precio de venta de LAT004
            "$ 1.680,00",  # con el 25 % de este descuento
            "activo",
            "latex interior 4 l",
            "empaquetado",
            "ver (2)",
        ):
            assert dato in latex, dato
        for dato in (
            "vto cemento suelto",
            "40%",
            "5 días",
            "$ 89,60",  # precio de venta de CEM001F (el kilo)
            "$ 53,76",  # con el 40 % de este descuento
            "inactivo",
            "bolsa de cemento 25 kg - a granel",
            "fraccionado",
            "ver (0)",
        ):
            assert dato in cemento, dato

    @pytest.mark.parametrize(
        "caso, indicador",
        [
            ("inactivo", "plazo desactivado"),
            ("hoy_dentro_del_rango", "descuento aplicándose"),
            ("hoy_fuera_del_rango", "fuera del rango de fechas"),
        ],
    )
    def test_indicador_de_la_duracion(self, cliente, paquete, caso, indicador):
        """[CP-359]"""
        hoy = timezone.localdate()
        manana = hoy + timedelta(days=1)
        if caso == "hoy_fuera_del_rango":  # el plazo es solo mañana
            DescPorPlazo.crear([paquete], "Promo", 15, *dia_mes(manana), *dia_mes(manana))
        else:  # el plazo es solo hoy
            plazo = DescPorPlazo.crear([paquete], "Promo", 15, *dia_mes(hoy), *dia_mes(hoy))
            if caso == "inactivo":
                plazo.desactivar()

        contenido = pagina(filtrar(cliente, q="Promo"))

        assert indicador in contenido
        otros = {"plazo desactivado", "descuento aplicándose", "fuera del rango de fechas"}
        assert not any(otro in contenido for otro in otros - {indicador})

    def test_paginacion_y_total(self, cliente, paquete):
        """[CP-360]"""
        for numero in range(1, 17):
            DescPorPlazo.crear([paquete], f"Plazo {numero:02d}", 10, 1, 1, 31, 3)

        primera, segunda = pedir(cliente), pedir(cliente, page=2)

        assert len(nombres(primera)) == 15
        assert len(nombres(segunda)) == 1
        assert nombres(primera) | nombres(segunda) == {f"Plazo {n:02d}" for n in range(1, 17)}
        assert primera.context["total_resultados"] == 16
        assert "16 descuentos" in texto(primera)

    def test_total_en_singular(self, cliente, descuentos):
        """[CP-361]"""
        contenido = texto(filtrar(cliente, q="Verano"))

        assert "1 descuento" in contenido
        assert "1 descuentos" not in contenido

    def test_sin_resultados(self, cliente, descuentos):
        """[CP-362]"""
        respuesta = filtrar(cliente, q="xyz")

        assert nombres(respuesta) == set()
        assert respuesta.context["total_resultados"] == 0
        assert "no se encontraron descuentos" in texto(respuesta)

    def test_la_lista_no_modifica_los_lotes(self, cliente, desc_expiracion):
        """[CP-363]"""
        vencido = timezone.localdate() - timedelta(days=1)
        desc_expiracion.producto.lotes.create(cant_unidades=Decimal("30"), fecha_expiracion=vencido)

        pedir(cliente, pestana="expiracion")

        assert desc_expiracion.producto.lotes.count() == 1  # lo quita la tarea diaria, no la lista
        desc_expiracion.producto.refresh_from_db()
        assert desc_expiracion.producto.cant_stock == Decimal("30")


# ############################################################################
# 3. FILTRO POR ESTADO Y BÚSQUEDA POR NOMBRE — CU-94, CU-95, D-185, D-186
# ############################################################################


class TestVerLotesDeDescuentos:
    """ "Ver (N)" de la pestaña por expiración (D-236, D-736)."""

    @pytest.fixture
    def latex(self, desc_expiracion):
        return ProductoEmpaquetado.objects.get(pk=desc_expiracion.producto_id)

    def test_ver_cuenta_los_lotes_y_avisa_lo_que_falta_cargar(self, cliente, latex):
        """[CP-454] caso 1"""
        latex.cargar_lotes([(Decimal("30"), timezone.localdate() + timedelta(days=60))])
        ProductoEmpaquetado.objects.filter(pk=latex.pk).update(cant_stock=Decimal("50"))

        contenido = pagina(pedir(cliente, pestana="expiracion"))

        # El botón apunta exactamente a la ventana de los lotes del producto, en inventario.
        assert f'hx-get="{reverse("inventario:ver_lotes", args=[latex.pk])}"' in contenido
        assert "ver (1)" in contenido
        assert "faltan cargar 20 unidades" in contenido  # el aviso, a la izquierda de "Ver"

    def test_sin_unidades_por_cargar_no_hay_aviso(self, cliente, latex):
        """[CP-454] caso 2"""
        hoy = timezone.localdate()
        latex.cargar_lotes(
            [(Decimal("20"), hoy + timedelta(days=60)), (Decimal("10"), hoy + timedelta(days=5))]
        )

        contenido = pagina(pedir(cliente, pestana="expiracion"))

        assert "ver (2)" in contenido
        assert "faltan cargar" not in contenido


class TestFiltrosDescuentos:
    @pytest.mark.parametrize(
        "pestana, estado, esperados",
        [
            ("plazo", "Activo", {"Verano"}),
            ("plazo", "Inactivo", {"Invierno"}),
            ("plazo", None, {"Verano", "Invierno"}),
            ("plazo", "activos", {"Verano", "Invierno"}),  # valor desconocido: no restringe
            ("expiracion", "Activo", {"Vencimiento latex"}),
            ("expiracion", "Inactivo", {"Vto cemento suelto"}),
            ("expiracion", None, {"Vencimiento latex", "Vto cemento suelto"}),
        ],
    )
    def test_filtrar_por_estado(self, cliente, descuentos, pestana, estado, esperados):
        """[CP-364]"""
        parametros = {"pestana": pestana}
        if estado is not None:
            parametros["estado"] = estado

        respuesta = filtrar(cliente, **parametros)

        assert nombres(respuesta) == esperados
        assert respuesta.context["total_resultados"] == len(esperados)

    @pytest.mark.parametrize(
        "busqueda, esperados",
        [
            ("Verano", {"Verano"}),
            ("VERANO", {"Verano"}),  # sin distinguir mayúsculas
            ("vier", {"Invierno"}),  # contiene el texto
            ("", {"Verano", "Invierno"}),  # sin texto: no restringe
            ("   ", {"Verano", "Invierno"}),
        ],
    )
    def test_buscar_por_nombre(self, cliente, descuentos, busqueda, esperados):
        """[CP-365]"""
        respuesta = filtrar(cliente, q=busqueda)

        assert nombres(respuesta) == esperados

    @pytest.mark.parametrize(
        "parametros, esperados",
        [
            ({"estado": "Activo", "q": "ver"}, {"Verano"}),
            ({"estado": "Inactivo", "q": "ver"}, set()),
            ({"pestana": "expiracion", "estado": "Activo", "q": "latex"}, {"Vencimiento latex"}),
            ({"pestana": "expiracion", "estado": "Activo", "q": "cemento"}, set()),
            ({"pestana": "expiracion", "q": "verano"}, set()),  # solo en su pestaña
        ],
    )
    def test_los_filtros_se_combinan(self, cliente, descuentos, parametros, esperados):
        """[CP-366]"""
        respuesta = filtrar(cliente, **parametros)

        assert nombres(respuesta) == esperados
        assert respuesta.context["total_resultados"] == len(esperados)

    def test_busqueda_sin_boton(self, cliente, descuentos):
        """[CP-367]"""
        contenido = pagina(pedir(cliente))

        assert 'name="q"' in contenido  # la barra de búsqueda
        assert not re.search(r"<button[^>]*>\s*buscar\s*</button>", contenido)

    def test_las_consultas_no_se_anuncian(self, cliente, descuentos, anuncios):
        """[CP-368]"""
        pedir(cliente)
        filtrar(cliente, pestana="expiracion", estado="Activo", q="latex")

        assert anuncios == []


# ############################################################################
# 21. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-413, D-414
# ############################################################################


class TestFiltrosAlterados:
    @pytest.mark.parametrize(
        "parametros, esperados",
        [
            # La búsqueda no se puede validar: no restringe.
            (
                {"pestana": "expiracion", "q": "lat\x00ex"},
                {"Vencimiento latex", "Vto cemento suelto"},
            ),
            # El estado no se puede validar: no restringe.
            ({"pestana": "plazo", "estado": "Act\x00ivo"}, {"Verano", "Invierno"}),
            # La pestaña no se puede validar: la de plazo, con el estado elegido.
            ({"pestana": "expir\x00acion", "estado": "Activo"}, {"Verano"}),
        ],
    )
    def test_un_filtro_que_no_se_puede_validar(self, cliente, descuentos, parametros, esperados):
        """[CP-816] pasos 1 a 3"""
        respuesta = filtrar(cliente, **parametros)

        assert respuesta.status_code == 200
        assert nombres(respuesta) == esperados

    def test_los_enlaces_de_las_paginas_llevan_los_filtros_validados(self, cliente, paquete):
        """[CP-816] paso 4"""
        for numero in range(1, 17):
            DescPorPlazo.crear([paquete], f"Plazo {numero:02d}", 10, 1, 1, 31, 3)

        respuesta = filtrar(cliente, pestana="plazo", estado="activos")

        assert len(nombres(respuesta)) == 15
        enlaces = re.findall(r'href="([^"]*page=2[^"]*)"', pagina(respuesta))
        assert enlaces
        assert not any("activos" in enlace for enlace in enlaces)


# ############################################################################
# LA DIRECCIÓN DE LA PANTALLA — D-859
# ############################################################################


class TestLaDireccionDeLaPantalla:
    @pytest.mark.parametrize(
        "pestana, alta",
        [("plazo", "descuentos:agregar_plazo"), ("expiracion", "descuentos:agregar_expiracion")],
    )
    def test_los_botones_de_los_filtros_no_cambian_la_direccion(self, db, pestana, alta):
        """[CP-1536]"""
        gerente = Client()
        gerente.force_login(crear_usuario(roles=Rol.objects.filter(pk=1)))
        contenido = pagina(gerente.get(reverse("descuentos:descuentos"), {"pestana": pestana}))

        formulario = re.search(r'<form\b[^>]*id="form-filtros".*?</form>', contenido, re.S)
        assert formulario, "la pantalla no tiene el formulario de los filtros"
        # El formulario lleva los filtros a la dirección (hx-push-url="true"), y lo
        # que está adentro lo hereda: cada elemento que hace un pedido tiene que
        # decir que no cambia la dirección, o la recarga después de una operación
        # abriría su ventana como página suelta.
        adentro = formulario.group(0).split(">", 1)[1]
        pedidos = re.findall(r"<[a-z]+\b[^>]*\bhx-(?:get|post)=[^>]*>", adentro)
        assert any(reverse(alta) in elemento for elemento in pedidos)
        for elemento in pedidos:
            assert 'hx-push-url="false"' in elemento, elemento
