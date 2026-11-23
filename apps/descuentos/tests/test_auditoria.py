"""
Pruebas de los logs de auditoría de descuentos (paso 2b de auditoría) — Gestión Gama.

Cada operación de descuentos se hace por su pantalla (o por la tarea de
medianoche, si es del sistema), como en las pruebas de cada pantalla, y se
verifica su log: el tipo, la operación, el módulo, el usuario y las instancias
anterior y posterior. Usan las mismas ayudas que las pruebas de cada pantalla.
El reloj, fijo.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1145 a D-1151
(docs/Auditoria/pruebas/PRUEBAS_auditoria_inventario_descuentos.md), con
D-1136 a D-1144.
"""

import logging
from datetime import date
from decimal import Decimal

import pytest
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.descuentos.tasks import revisar_descuentos
from apps.inventario.models import ProductoEmpaquetado
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from . import test_vistas_alta_expiracion as alta_automatica
from . import test_vistas_alta_manual_expiracion as alta_expiracion
from . import test_vistas_alta_plazo as alta_plazo
from . import test_vistas_baja_expiracion as baja_expiracion
from . import test_vistas_baja_plazo as baja_plazo
from . import test_vistas_estado_plazo as estado_plazo
from . import test_vistas_modificar_expiracion as modificar_expiracion
from . import test_vistas_modificar_plazo as modificar_plazo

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


def de_la_gerente(log, gerente, tipo):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Descuentos",
        gerente,
        "Gabriela Gómez",
    )


def del_sistema(log, tipo):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Descuentos",
        None,
        "Sistema",
    )


def expirable(datos_paquete, nombre, codigo, lotes):
    """Un empaquetado expirable, stock 30, con esos lotes (cantidad, vencimiento)."""
    producto = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre=nombre,
            cod_producto=codigo,
            es_expirable=True,
            cant_stock=Decimal("30"),
        )
    )
    producto.cargar_lotes(lotes)
    return producto


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


def fallidos(anuncios, operaciones):
    """Los anuncios de esas operaciones como fallidas, con lo que falló."""
    return [
        (a["operacion"], a["error"])
        for a in anuncios
        if a["operacion"] in operaciones and not a["exito"]
    ]


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez."""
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
def latex(datos_paquete, reloj):
    """LAT004 "Latex interior 4 L", expirable, stock 30, con un lote que vence el 30/12/2026."""
    return expirable(
        datos_paquete, "Latex interior 4 L", "LAT004", [(Decimal("30"), date(2026, 12, 30))]
    )


# ############################################################################
# 1. LOS DESCUENTOS POR PLAZO — D-1145, D-1146
# ############################################################################


class TestLosDescuentosPorPlazo:
    def test_el_alta_de_un_descuento_por_plazo(self, cliente, gerente, paquete, otro_paquete):
        """[CP-2070]"""
        datos = alta_plazo.formulario([paquete, otro_paquete])
        alta_plazo.enviar(cliente, alta_plazo.URL_GUARDAR, datos)
        alta_plazo.enviar(cliente, alta_plazo.URL_CONFIRMAR, datos)

        log = el_log("Alta de descuento por plazo")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior is None
        descuento = log.instancia_posterior["descuento"]
        assert (
            descuento["nombre_desc"],
            descuento["porcentaje_desc"],
            descuento["estado_desc"],
            descuento["baja"],
        ) == ("Verano", 20, "Activo", False)
        assert (
            descuento["dia_inicio"],
            descuento["mes_inicio"],
            descuento["dia_finalizacion"],
            descuento["mes_finalizacion"],
        ) == (1, 1, 31, 3)
        assert descuento["productos"] == [
            {"cod_producto": "TOR001", "nombre": "Caja de tornillos 6x40"},
            {"cod_producto": "TOR002", "nombre": "Caja de tornillos 8x60"},
        ]

    def test_la_modificacion_de_un_descuento_por_plazo(self, cliente, gerente, desc_plazo):
        """[CP-2071]"""
        modificar_plazo.enviar(
            cliente, modificar_plazo.URL_CONFIRMAR, desc_plazo.pk, modificar_plazo.datos()
        )

        log = el_log("Modificación de descuento por plazo")
        assert de_la_gerente(log, gerente, "Modificación")
        antes = log.instancia_anterior["descuento"]
        despues = log.instancia_posterior["descuento"]
        assert (antes["nombre_desc"], antes["porcentaje_desc"]) == ("Verano", 20)
        assert (despues["nombre_desc"], despues["porcentaje_desc"]) == ("Verano 2027", 25)
        assert despues["productos"] == [
            {"cod_producto": "TOR001", "nombre": "Caja de tornillos 6x40"}
        ]

    def test_la_baja_de_un_descuento_por_plazo(self, cliente, gerente, desc_plazo):
        """[CP-2072]"""
        baja_plazo.pedir_baja(cliente, desc_plazo.pk)
        baja_plazo.confirmar(cliente, desc_plazo.pk)

        log = el_log("Baja de descuento por plazo")
        assert de_la_gerente(log, gerente, "Baja")
        assert log.instancia_anterior["descuento"]["baja"] is False
        assert log.instancia_posterior["descuento"]["baja"] is True

    def test_la_activacion_y_la_desactivacion(self, cliente, gerente, desc_plazo):
        """[CP-2073]"""
        estado_plazo.pedir(cliente, estado_plazo.URL_DESACTIVAR, desc_plazo.pk)
        estado_plazo.pedir(cliente, estado_plazo.URL_ACTIVAR, desc_plazo.pk)

        desactivacion = el_log("Desactivación de descuento por plazo")
        assert de_la_gerente(desactivacion, gerente, "Modificación")
        assert desactivacion.instancia_anterior["descuento"]["estado_desc"] == "Activo"
        assert desactivacion.instancia_posterior["descuento"]["estado_desc"] == "Inactivo"

        activacion = el_log("Activación de descuento por plazo")
        assert de_la_gerente(activacion, gerente, "Modificación")
        assert activacion.instancia_anterior["descuento"]["estado_desc"] == "Inactivo"
        assert activacion.instancia_posterior["descuento"]["estado_desc"] == "Activo"


# ############################################################################
# 2. LOS DESCUENTOS POR EXPIRACIÓN — D-1145
# ############################################################################


class TestLosDescuentosPorExpiracion:
    def test_el_alta_de_un_descuento_por_expiracion(self, cliente, gerente, latex):
        """[CP-2074]"""
        alta_expiracion.ventana(cliente)
        alta_expiracion.confirmar(cliente, alta_expiracion.formulario(latex))

        log = el_log("Alta de descuento por expiración")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior is None
        descuento = log.instancia_posterior["descuento"]
        assert (
            descuento["nombre_desc"],
            descuento["porcentaje_desc"],
            descuento["dias_anticipacion"],
            descuento["baja"],
        ) == ("Vencimiento latex", 25, 10, False)
        assert "LAT004" in descuento["producto"]

    def test_el_alta_que_pide_el_alta_de_un_producto(self, cliente, gerente, latex):
        """[CP-2079]"""
        alta_automatica.enviar(
            cliente, alta_automatica.URL_CONFIRMAR, latex, alta_automatica.formulario()
        )

        log = el_log("Alta de descuento por expiración")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior is None
        descuento = log.instancia_posterior["descuento"]
        assert (
            descuento["nombre_desc"],
            descuento["porcentaje_desc"],
            descuento["dias_anticipacion"],
            descuento["baja"],
        ) == ("Vencimiento latex", 25, 10, False)
        assert "LAT004" in descuento["producto"]

    def test_la_modificacion_de_un_descuento_por_expiracion(self, cliente, gerente, latex):
        """[CP-2075]"""
        descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
        modificar_expiracion.enviar(
            cliente,
            modificar_expiracion.URL_CONFIRMAR,
            descuento.pk,
            modificar_expiracion.datos(
                nombre_desc="Vencimiento latex", porcentaje_desc="30", dias_anticipacion="15"
            ),
        )

        log = el_log("Modificación de descuento por expiración")
        assert de_la_gerente(log, gerente, "Modificación")
        antes = log.instancia_anterior["descuento"]
        despues = log.instancia_posterior["descuento"]
        assert (antes["porcentaje_desc"], antes["dias_anticipacion"]) == (25, 10)
        assert (despues["porcentaje_desc"], despues["dias_anticipacion"]) == (30, 15)

    def test_la_baja_de_un_descuento_por_expiracion(self, cliente, gerente, latex):
        """[CP-2076]"""
        descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
        baja_expiracion.pedir_baja(cliente, descuento.pk)
        baja_expiracion.confirmar(cliente, descuento.pk)

        log = el_log("Baja de descuento por expiración")
        assert de_la_gerente(log, gerente, "Baja")
        assert log.instancia_anterior["descuento"]["baja"] is False
        assert log.instancia_posterior["descuento"]["baja"] is True


# ############################################################################
# 3. LA TAREA DE MEDIANOCHE — D-1146, D-1150
# ############################################################################


@pytest.fixture
def descuentos_de_la_tarea(datos_paquete, paquete):
    """
    Los descuentos de CP-2077: "Vencimiento latex" (LAT004, lote del
    01/12/2026, 10 días), inactivo; "Vencimiento latex exterior" (LAT005, lote
    del 21/11/2026), activo; y los por plazo "Verano" (22/11 al 31/12) y
    "Primavera" (01/09 al 21/11).
    """
    with freeze_time("2026-11-18 10:00:00-03:00"):
        interior = expirable(
            datos_paquete,
            "Latex interior 4 L",
            "LAT004",
            [(Decimal("30"), date(2026, 12, 1))],
        )
        empieza = DescPorExpiracion.crear("Vencimiento latex", 25, 10, interior)
        exterior = expirable(
            datos_paquete,
            "Latex exterior 4 L",
            "LAT005",
            [(Decimal("30"), date(2026, 11, 21))],
        )
        termina = DescPorExpiracion.crear("Vencimiento latex exterior", 25, 10, exterior)
        DescPorPlazo.crear([paquete], "Verano", 20, 22, 11, 31, 12)
        DescPorPlazo.crear([paquete], "Primavera", 15, 1, 9, 21, 11)
    assert (empieza.estado_desc, termina.estado_desc) == ("Inactivo", "Activo")
    return empieza, termina


class TestLaTareaDeMedianoche:
    def test_el_inicio_y_el_fin_de_los_descuentos(self, descuentos_de_la_tarea):
        """[CP-2077]"""
        with freeze_time("2026-11-22 00:00:00-03:00"):
            revisar_descuentos(fecha=date(2026, 11, 22))

        inicio = el_log("Inicio de descuento por expiración")
        assert del_sistema(inicio, "Modificación")
        assert inicio.instancia_anterior["descuento"]["nombre_desc"] == "Vencimiento latex"
        assert inicio.instancia_anterior["descuento"]["estado_desc"] == "Inactivo"
        assert inicio.instancia_posterior["descuento"]["estado_desc"] == "Activo"

        fin = el_log("Fin de descuento por expiración")
        assert del_sistema(fin, "Modificación")
        assert fin.instancia_anterior["descuento"]["nombre_desc"] == "Vencimiento latex exterior"
        assert fin.instancia_anterior["descuento"]["estado_desc"] == "Activo"
        assert fin.instancia_posterior["descuento"]["estado_desc"] == "Inactivo"

        # Los descuentos por plazo que entran o salen de vigencia no tienen log (D-1146).
        assert LogAuditoria.objects.filter(operacion__contains="por plazo").count() == 0

    def test_si_el_log_de_un_descuento_falla_la_tarea_sigue(
        self, descuentos_de_la_tarea, monkeypatch, caplog
    ):
        """[CP-2078]"""
        empieza, termina = descuentos_de_la_tarea
        original = LogAuditoria.save
        llamadas = []

        def falla_el_primero(self, *args, **kwargs):
            llamadas.append(self.operacion)
            if len(llamadas) == 1:
                raise RuntimeError("no se pudo guardar el log")
            return original(self, *args, **kwargs)

        monkeypatch.setattr(LogAuditoria, "save", falla_el_primero)

        with freeze_time("2026-11-22 00:00:00-03:00"), caplog.at_level(logging.ERROR):
            revisar_descuentos(fecha=date(2026, 11, 22))

        # La tarea recorre los descuentos sin un orden fijo: el que se procesó
        # primero es el que falló.
        empieza.refresh_from_db()
        termina.refresh_from_db()
        fallo, siguio = llamadas[0], llamadas[1]
        assert {fallo, siguio} == {
            "Inicio de descuento por expiración",
            "Fin de descuento por expiración",
        }
        # El que falló quedó como estaba y sin log; el otro cambió y tiene el suyo.
        assert logs(fallo) == []
        assert len(logs(siguio)) == 1
        if fallo == "Inicio de descuento por expiración":
            assert (empieza.estado_desc, termina.estado_desc) == ("Inactivo", "Inactivo")
            assert "No se pudo revisar el descuento Vencimiento latex." in caplog.text
        else:
            assert (empieza.estado_desc, termina.estado_desc) == ("Activo", "Activo")
            assert "No se pudo revisar el descuento Vencimiento latex exterior." in caplog.text

    def test_la_falla_de_la_tarea_se_anuncia(self, descuentos_de_la_tarea, monkeypatch, anuncios):
        """[CP-2133] paso 1"""

        def falla(self, *args, **kwargs):
            raise RuntimeError("no se pudo guardar el log")

        monkeypatch.setattr(LogAuditoria, "save", falla)

        with freeze_time("2026-11-22 00:00:00-03:00"):
            revisar_descuentos(fecha=date(2026, 11, 22))

        assert sorted(
            fallidos(
                anuncios,
                {"Inicio de descuento por expiración", "Fin de descuento por expiración"},
            )
        ) == [
            ("Fin de descuento por expiración", "no se pudo guardar el log"),
            ("Inicio de descuento por expiración", "no se pudo guardar el log"),
        ]
