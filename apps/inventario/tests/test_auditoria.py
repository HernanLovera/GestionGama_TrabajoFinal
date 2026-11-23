"""
Pruebas de los logs de auditoría de inventario (paso 2b de auditoría) — Gestión Gama.

Cada operación de inventario se hace por su pantalla (o por su tarea, si es del
sistema), como en las pruebas de cada pantalla, y se verifica su log: el tipo,
la operación, el módulo, el usuario y las instancias anterior y posterior.
Usan las mismas ayudas que las pruebas de cada pantalla. El reloj, fijo.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1145 a D-1151
(docs/Auditoria/pruebas/PRUEBAS_auditoria_inventario_descuentos.md), con
D-1136 a D-1144.
"""

from datetime import date
from decimal import Decimal

import pytest
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import Marca, ProductoEmpaquetado
from apps.inventario.tasks import revisar_lotes
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import CONTRASENA, crear_usuario

from . import test_vistas_alta_producto as alta
from . import test_vistas_baja_producto as baja
from . import test_vistas_clasificaciones as clasificaciones
from . import test_vistas_formula as formula
from . import test_vistas_fraccionar as fraccionar
from . import test_vistas_lotes as lotes
from . import test_vistas_modificar_producto as modificar
from . import test_vistas_umbral as umbral

pytestmark = pytest.mark.django_db

AHORA = "2026-11-22 10:00:00-03:00"


# ---------------------------------------------------------------------------- ayudas


def logs(operacion):
    """Los logs de la operación, en el orden en que se registraron."""
    return list(LogAuditoria.objects.filter(operacion=operacion).order_by("pk"))


def el_log(operacion):
    """El único log de la operación."""
    [log] = logs(operacion)
    return log


def de_la_gerente(log, gerente, tipo, modulo="Inventario"):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        modulo,
        gerente,
        "Gabriela Gómez",
    )


def del_sistema(log, tipo, modulo="Inventario"):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        modulo,
        None,
        "Sistema",
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez, con su contraseña de prueba."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def cliente(client, gerente, reloj):
    """El navegador con la sesión de la gerente, iniciada a la hora del reloj."""
    client.force_login(gerente)
    return client


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def latex(datos_paquete, reloj):
    """LAT004 "Latex interior 4 L", expirable, stock 30, sin lotes."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("30"),
        )
    )


# ############################################################################
# 1. LAS CLASIFICACIONES — D-1145
# ############################################################################


NUEVAS = {
    "marca": "Bosch",
    "modelo": "GSB 13",
    "categoria": "Herramientas eléctricas",
    "tamano": "13 mm",
}
NOMBRES = {"marca": "marca", "modelo": "modelo", "categoria": "categoría", "tamano": "tamaño"}


class TestLasClasificaciones:
    @pytest.mark.parametrize("tipo", list(NUEVAS))
    def test_el_alta_de_una_clasificacion(self, cliente, gerente, tipo):
        """[CP-2058]"""
        cliente.post(clasificaciones.url_alta(tipo), {"nombre": NUEVAS[tipo]})

        log = el_log(f"Alta de {NOMBRES[tipo]}")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior is None
        esperada = {"nombre": NUEVAS[tipo], "baja": False}
        if tipo == "categoria":
            esperada["padre"] = None
        assert log.instancia_posterior == {NOMBRES[tipo]: esperada}

    @pytest.mark.parametrize("tipo", list(NUEVAS))
    def test_la_baja_de_una_clasificacion(self, cliente, gerente, tipo):
        """[CP-2059]"""
        objeto = clasificaciones.crear(tipo, NUEVAS[tipo])
        cliente.get(clasificaciones.url_solicitar_baja(tipo, objeto.pk), HTTP_HX_REQUEST="true")
        cliente.post(clasificaciones.url_confirmar_baja(tipo, objeto.pk), HTTP_HX_REQUEST="true")

        log = el_log(f"Baja de {NOMBRES[tipo]}")
        assert de_la_gerente(log, gerente, "Baja")
        antes = log.instancia_anterior[NOMBRES[tipo]]
        despues = log.instancia_posterior[NOMBRES[tipo]]
        assert (antes["nombre"], antes["baja"]) == (NUEVAS[tipo], False)
        assert (despues["nombre"], despues["baja"]) == (NUEVAS[tipo], True)


# ############################################################################
# 2. LOS PRODUCTOS — D-1145
# ############################################################################


class TestLosProductos:
    def test_el_alta_de_un_producto_fraccionable(self, cliente, gerente, datos_paquete):
        """[CP-2060]"""
        datos = alta.formulario(
            datos_paquete,
            nombre="Caja de clavos 2 pulgadas",
            cod_producto="CLV001",
            es_fraccionable=True,
            cod_fraccionable="CLV001F",
        )
        alta.enviar(cliente, alta.URL_AGREGAR, datos)
        alta.enviar(cliente, alta.URL_CONFIRMAR, datos)

        log = el_log("Alta de producto")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior is None
        producto = log.instancia_posterior["producto"]
        fraccionado = log.instancia_posterior["fraccionado"]
        assert (producto["cod_producto"], producto["marca"], producto["precio_venta"]) == (
            "CLV001",
            "Bahco",
            "2240.00",
        )
        assert producto["cant_stock"] == "40.00"
        assert (fraccionado["cod_producto"], fraccionado["precio_venta"]) == ("CLV001F", "22.40")
        assert fraccionado["cant_stock"] == "0.00"

    def test_la_modificacion_de_un_producto(self, cliente, gerente, paquete_fraccionable):
        """[CP-2061]"""
        paquete = paquete_fraccionable
        modificar.enviar(
            cliente,
            modificar.URL_CONFIRMAR,
            paquete,
            modificar.datos_empaquetado(paquete, precio_compra="1200.00"),
        )

        log = el_log("Modificación de producto")
        assert de_la_gerente(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["producto"]["precio_compra"], antes["producto"]["precio_venta"]) == (
            "1000.00",
            "2240.00",
        )
        assert (despues["producto"]["precio_compra"], despues["producto"]["precio_venta"]) == (
            "1200.00",
            "2688.00",
        )
        # El fraccionado, afectado: su identificación y solo lo que cambió.
        assert antes["fraccionado"] == {
            "cod_producto": "CLV001F",
            "nombre": "Caja de clavos 2 pulgadas - a granel",
            "precio_venta": "22.40",
        }
        assert despues["fraccionado"] == {
            "cod_producto": "CLV001F",
            "nombre": "Caja de clavos 2 pulgadas - a granel",
            "precio_venta": "26.88",
        }

    def test_la_baja_de_un_producto(
        self, cliente, gerente, datos_paquete, paquete_fraccionable, latex
    ):
        """[CP-2062]"""
        # Paso 1: con su fraccionado.
        baja.pedir_baja(cliente, paquete_fraccionable)
        baja.confirmar_baja(cliente, paquete_fraccionable)

        log = el_log("Baja de producto")
        assert de_la_gerente(log, gerente, "Baja")
        for parte in ("producto", "fraccionado"):
            assert log.instancia_anterior[parte]["baja"] is False
            assert log.instancia_posterior[parte]["baja"] is True
        assert log.instancia_posterior["fraccionado"]["cod_producto"] == "CLV001F"

        # Paso 2: con su descuento por expiración, afectado; el anterior, ya dado
        # de baja, no figura.
        latex.cargar_lotes([(Decimal("30"), date(2026, 12, 30))])
        DescPorExpiracion.crear("Promoción latex anterior", 10, 5, latex).dar_baja()
        DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
        baja.pedir_baja(cliente, latex)
        baja.confirmar_baja(cliente, latex)

        log = logs("Baja de producto")[1]
        assert log.instancia_anterior["producto"]["cod_producto"] == "LAT004"
        assert log.instancia_anterior["descuento por expiración"] == {
            "nombre_desc": "Vencimiento latex",
            "baja": False,
        }
        assert log.instancia_posterior["descuento por expiración"] == {
            "nombre_desc": "Vencimiento latex",
            "baja": True,
        }
        assert "descuento por expiración 2" not in log.instancia_posterior

        # Paso 3: el paquete y su fraccionado, cada uno con su descuento.
        silicona = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Caja de cartuchos de silicona x 12",
                cod_producto="SIL012",
                es_expirable=True,
                es_fraccionable=True,
                cod_fraccionable="SIL012F",
                cant_paquete=Decimal("12"),
            )
        )
        silicona.cargar_lotes([(Decimal("40"), date(2026, 12, 30))])
        DescPorExpiracion.crear("Vencimiento silicona", 20, 10, silicona)
        DescPorExpiracion.crear(
            "Vencimiento silicona suelta", 15, 10, silicona.producto_fraccionado
        )
        baja.pedir_baja(cliente, silicona)
        baja.confirmar_baja(cliente, silicona)

        log = logs("Baja de producto")[2]
        partes = ("descuento por expiración", "descuento por expiración 2")
        nombres = {log.instancia_anterior[parte]["nombre_desc"] for parte in partes}
        assert nombres == {"Vencimiento silicona", "Vencimiento silicona suelta"}
        for parte in partes:
            nombre = log.instancia_anterior[parte]["nombre_desc"]
            assert log.instancia_anterior[parte] == {"nombre_desc": nombre, "baja": False}
            assert log.instancia_posterior[parte] == {"nombre_desc": nombre, "baja": True}

    def test_el_fraccionamiento_de_un_producto(self, cliente, gerente, paquete_fraccionable):
        """[CP-2063]"""
        fraccionar.enviar(cliente, fraccionar.URL_CONFIRMAR, paquete_fraccionable, "2")

        log = el_log("Fraccionamiento de producto")
        assert de_la_gerente(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["producto"]["cant_stock"], despues["producto"]["cant_stock"]) == (
            "40.00",
            "38.00",
        )
        assert (antes["fraccionado"]["cant_stock"], antes["fraccionado"]["estado_stock"]) == (
            "0.00",
            "Sin stock",
        )
        assert (despues["fraccionado"]["cant_stock"], despues["fraccionado"]["estado_stock"]) == (
            "200.00",
            "Stock ideal",
        )

    def test_la_modificacion_del_umbral_minimo(self, cliente, gerente, paquete):
        """[CP-2064]"""
        umbral.enviar(cliente, umbral.URL_CONFIRMAR, paquete, "50")

        log = el_log("Modificación de umbral mínimo")
        assert de_la_gerente(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior["producto"], log.instancia_posterior["producto"]
        assert (antes["umbral_minimo"], antes["estado_stock"]) == (10, "Stock ideal")
        assert (despues["umbral_minimo"], despues["estado_stock"]) == (50, "Stock bajo")
        assert despues["cod_producto"] == "TOR001"


# ############################################################################
# 3. LOS LOTES — D-1145, D-1149, D-1150
# ############################################################################


class TestLosLotes:
    def test_la_carga_de_lotes_pedida_por_el_sistema(self, cliente, gerente, latex, anuncios):
        """[CP-2065]"""
        lotes.pedir(cliente, lotes.URL_CARGAR, latex)
        lotes.agregar(cliente, latex, "30", date(2026, 12, 30))
        lotes.enviar(cliente, lotes.URL_CONFIRMAR, latex)

        log = el_log("Carga de lotes")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior["producto"]["lotes"] == []
        assert log.instancia_posterior["producto"]["lotes"] == [
            {"cant_unidades": "30.00", "fecha_expiracion": "2026-12-30"}
        ]
        assert logs("Modificación de lotes") == []
        assert [a["operacion"] for a in anuncios] == ["Carga de lotes"]

    def test_la_modificacion_de_lotes_del_usuario(self, cliente, gerente, latex, anuncios):
        """[CP-2066]"""
        latex.cargar_lotes([(Decimal("30"), date(2026, 12, 30))])
        ventana = lotes.pedir(cliente, lotes.URL_MODIFICAR, latex)
        [lote] = lotes.identificadores(ventana)
        lotes.enviar(cliente, lotes.URL_QUITAR, latex, quitar=lote)
        lotes.agregar(cliente, latex, "10", date(2026, 12, 30))
        lotes.agregar(cliente, latex, "20", date(2027, 1, 15))
        lotes.enviar(cliente, lotes.URL_CONFIRMAR, latex)

        log = el_log("Modificación de lotes")
        assert de_la_gerente(log, gerente, "Modificación")
        assert log.instancia_anterior["producto"]["lotes"] == [
            {"cant_unidades": "30.00", "fecha_expiracion": "2026-12-30"}
        ]
        assert log.instancia_posterior["producto"]["lotes"] == [
            {"cant_unidades": "10.00", "fecha_expiracion": "2026-12-30"},
            {"cant_unidades": "20.00", "fecha_expiracion": "2027-01-15"},
        ]
        assert logs("Carga de lotes") == []
        assert [a["operacion"] for a in anuncios] == ["Modificación de lotes"]

    def test_el_vencimiento_de_lotes(self, datos_paquete, paquete):
        """[CP-2067]"""
        with freeze_time("2026-11-20 10:00:00-03:00"):
            latex = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Latex interior 4 L",
                    cod_producto="LAT004",
                    es_expirable=True,
                    cant_stock=Decimal("30"),
                )
            )
            latex.cargar_lotes(
                [(Decimal("10"), date(2026, 11, 21)), (Decimal("20"), date(2027, 1, 15))]
            )
            DescPorExpiracion.crear("Promoción latex anterior", 10, 5, latex).dar_baja()
            descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
            assert descuento.estado_desc == "Activo"
            sellador = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Sellador acrílico 500 g",
                    cod_producto="SEL500",
                    es_expirable=True,
                    cant_stock=Decimal("15"),
                )
            )
            sellador.cargar_lotes(
                [(Decimal("5"), date(2026, 11, 21)), (Decimal("10"), date(2026, 11, 25))]
            )
            DescPorExpiracion.crear("Vencimiento sellador", 20, 10, sellador)

        with freeze_time("2026-11-22 00:05:00-03:00"):
            revisar_lotes(fecha=date(2026, 11, 22))

        por_producto = {
            log.instancia_anterior["producto"]["cod_producto"]: log
            for log in logs("Vencimiento de lotes")
        }
        # TOR001 no es expirable: no tiene log.
        assert set(por_producto) == {"LAT004", "SEL500"}
        log = por_producto["LAT004"]
        assert del_sistema(log, "Baja")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert antes["producto"]["cod_producto"] == "LAT004"
        assert (antes["producto"]["cant_stock"], despues["producto"]["cant_stock"]) == (
            "30.00",
            "20.00",
        )
        assert antes["producto"]["lotes"] == [
            {"cant_unidades": "10.00", "fecha_expiracion": "2026-11-21"},
            {"cant_unidades": "20.00", "fecha_expiracion": "2027-01-15"},
        ]
        assert despues["producto"]["lotes"] == [
            {"cant_unidades": "20.00", "fecha_expiracion": "2027-01-15"}
        ]
        assert antes["descuento por expiración"] == {
            "nombre_desc": "Vencimiento latex",
            "estado_desc": "Activo",
        }
        assert despues["descuento por expiración"] == {
            "nombre_desc": "Vencimiento latex",
            "estado_desc": "Inactivo",
        }
        # SEL500: su descuento sigue activo por el lote del 25/11, sin afectado.
        log = por_producto["SEL500"]
        assert del_sistema(log, "Baja")
        assert "descuento por expiración" not in log.instancia_anterior
        assert "descuento por expiración" not in log.instancia_posterior


# ############################################################################
# 4. LA FÓRMULA Y LAS FALLAS — D-1147, D-1136
# ############################################################################


class TestLaFormulaYLasFallas:
    def test_la_modificacion_de_la_formula(
        self, cliente, gerente, datos_paquete, paquete, paquete_fraccionable
    ):
        """[CP-2068]"""
        # Sin precio de compra: la fórmula no lo recalcula.
        ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de tarugos 8 mm",
                cod_producto="TAR008",
                precio_compra=Decimal("0"),
            )
        )
        formula.enviar(
            cliente, formula.URL_CONFIRMAR, iva="21", ganancia="110", password=CONTRASENA
        )

        log = el_log("Modificación de fórmula de cálculo")
        assert de_la_gerente(log, gerente, "Modificación")
        assert log.instancia_anterior == {"fórmula": {"iva": 21, "ganancia": 103}}
        assert log.instancia_posterior == {
            "fórmula": {"iva": 21, "ganancia": 110},
            "productos recalculados": 3,
        }

    def test_si_el_log_falla_la_operacion_no_se_realiza(
        self, cliente, gerente, anuncios, monkeypatch
    ):
        """[CP-2069]"""

        def falla(*args, **kwargs):
            raise RuntimeError("no se pudo guardar el log")

        monkeypatch.setattr(LogAuditoria, "save", falla)

        respuesta = cliente.post(clasificaciones.url_alta("marca"), {"nombre": "Bosch"})

        assert not Marca.objects.filter(nombre="Bosch").exists()
        assert LogAuditoria.objects.count() == 0
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [("Alta de marca", False)]
        assert "no se pudo dar de alta la marca" in respuesta.content.decode().lower()
