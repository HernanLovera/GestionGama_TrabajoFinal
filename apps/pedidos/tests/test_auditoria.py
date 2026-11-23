"""
Pruebas de los logs de auditoría de pedidos (paso 2e de auditoría) — Gestión Gama.

Cada operación de pedidos se hace por su pantalla (el pedido automático, por
su tarea), como en las pruebas de cada pantalla, y se verifica su log: el
tipo, la operación, el módulo, el usuario y las instancias anterior y
posterior. Usan las mismas ayudas que las pruebas de cada pantalla. El reloj,
fijo; los correos, los de prueba de Django.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1167 a D-1175
(docs/Auditoria/pruebas/PRUEBAS_auditoria_proveedores_pedidos.md), con D-1136
a D-1166.
"""

from decimal import Decimal

import pytest
from django.core import mail

from apps.auditoria.models import LogAuditoria
from apps.pedidos.models import Pedido
from apps.pedidos.tasks import realizar_pedido_automatico
from apps.proveedores.models import Consulta
from apps.proveedores.tests import test_auditoria as de_proveedores
from apps.proveedores.tests.test_auditoria import consultar, responder

from . import test_vistas_crear_pedido as crear
from . import test_vistas_llegada as llegada
from . import test_vistas_pedido_desde_consulta as desde_consulta
from . import test_vistas_rechazo as rechazo
from .conftest import guardar_pedido

pytestmark = pytest.mark.django_db

# Los datos de las pruebas de auditoría de proveedores: la gerente, los
# productos, Distribuidora Pérez con su catálogo y López Herramientas.
gerente = de_proveedores.gerente
navegador = de_proveedores.navegador
reloj = de_proveedores.reloj
media = de_proveedores.media
productos = de_proveedores.productos
perez = de_proveedores.perez
lopez = de_proveedores.lopez


# ---------------------------------------------------------------------------- ayudas


def logs(operacion=None):
    """Los logs (de la operación, si se indica), en el orden en que se registraron."""
    todos = LogAuditoria.objects.order_by("pk")
    return list(todos if operacion is None else todos.filter(operacion=operacion))


def el_log(operacion):
    """El único log de la operación."""
    [log] = logs(operacion)
    return log


def de(log, quien, tipo):
    """El log es de ese tipo, del módulo de pedidos y de quien la hizo (o del sistema)."""
    nombre = "Sistema" if quien is None else f"{quien.nombre_usuario} {quien.apellido_usuario}"
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Pedidos",
        quien,
        nombre,
    )


def los_productos(pedido):
    """Los productos de un pedido de una instancia: código, cantidad y precio total."""
    return [
        (fila["cod_producto"], fila["cantidad"], fila["precio_total_compra"])
        for fila in pedido["productos"]
    ]


def respondida(gerente, perez, lopez, productos):
    """La consulta CON-00000001, respondida: Pérez ofrece 20 TOR001 a 950,00; López, nada."""
    consulta = consultar(
        gerente, [perez, lopez], [(productos["tornillos"], 20), (productos["martillo"], 5)]
    )
    responder(perez, {"TOR001": "si", "MAR001": "no"}, {"TOR001": "950.00"})
    responder(lopez, {"TOR001": "no", "MAR001": "no"})
    consulta.refresh_from_db()
    return consulta


# ############################################################################
# 3. LOS PEDIDOS — D-1167, D-1172, D-1173
# ############################################################################


class TestLosPedidos:
    def test_el_pedido_de_mercancia(self, navegador, gerente, perez):
        """[CP-2127]"""
        fila = perez.catalogo.items.get(cod_prod_prov="LT-01/b")
        crear.pedido(navegador, crear.URL_APLICAR, crear.datos(perez, [(fila, "20")], precios=True))

        log = el_log("Pedido de mercancía")
        assert de(log, gerente, "Alta")
        assert log.instancia_anterior is None
        pedido = log.instancia_posterior["pedido"]
        assert (pedido["cod_pedido"], pedido["estado_pedido"], pedido["es_automatico"]) == (
            "PED-00000001",
            "Pendiente",
            False,
        )
        assert pedido["proveedor"] == "Distribuidora Pérez S.R.L."
        assert los_productos(pedido) == [("TOR001", 20, "19000.00")]
        assert len(mail.outbox) == 1

    def test_si_falla_el_log_del_pedido(self, navegador, perez, monkeypatch):
        """[CP-2128]"""
        de_proveedores.falla_el_log(monkeypatch)
        fila = perez.catalogo.items.get(cod_prod_prov="LT-01/b")

        crear.pedido(navegador, crear.URL_APLICAR, crear.datos(perez, [(fila, "20")], precios=True))

        assert not Pedido.objects.exists()
        assert logs() == []
        assert mail.outbox == []
        pantalla = crear.texto(navegador.get("/pedidos/"))
        assert "no se pudo enviar el correo al proveedor. intente nuevamente." in pantalla

    def test_el_pedido_desde_una_consulta(self, navegador, gerente, perez, lopez, productos):
        """[CP-2129]"""
        consulta = respondida(gerente, perez, lopez, productos)
        de_perez = consulta.respuestas.get(proveedor=perez)

        confirmacion = desde_consulta.pedido(
            navegador, desde_consulta.URL_CONFIRMAR, de_perez, desde_consulta.datos()
        )
        desde_consulta.pedido(
            navegador, desde_consulta.URL_APLICAR, de_perez, desde_consulta.ocultos(confirmacion)
        )

        log = el_log("Pedido de mercancía")
        assert de(log, gerente, "Alta")
        pedido = log.instancia_posterior["pedido"]
        assert pedido["consulta"] == "CON-00000001"
        assert los_productos(pedido) == [("TOR001", 20, "19000.00")]
        assert (
            log.instancia_anterior["consulta"]["estado"],
            log.instancia_posterior["consulta"]["estado"],
        ) == ("Respondida", "Finalizada")

    def test_el_pedido_de_reposicion_automatica(self, gerente, perez, lopez, productos, reloj):
        """[CP-2130]"""
        consulta = respondida(gerente, perez, lopez, productos)
        Consulta.objects.filter(pk=consulta.pk).update(es_automatica=True, usuario=None, mensaje="")

        realizar_pedido_automatico(consulta.pk)

        log = el_log("Pedido de reposición automática")
        assert de(log, None, "Alta")
        pedido = log.instancia_posterior["pedido"]
        assert (pedido["es_automatico"], pedido["proveedor"]) == (
            True,
            "Distribuidora Pérez S.R.L.",
        )
        assert los_productos(pedido) == [("TOR001", 20, "19000.00")]
        assert (
            log.instancia_anterior["consulta"]["estado"],
            log.instancia_posterior["consulta"]["estado"],
        ) == ("Respondida", "Finalizada")

    def test_la_llegada_de_un_pedido(self, navegador, gerente, perez, productos):
        """[CP-2131]"""
        tornillos, martillo = productos["tornillos"], productos["martillo"]
        type(tornillos).objects.filter(pk=tornillos.pk).update(cant_stock=Decimal("7"))
        type(martillo).objects.filter(pk=martillo.pk).update(cant_stock=Decimal("3"))
        for producto in (tornillos, martillo):
            producto.refresh_from_db()
            producto.save()  # recalcula el estado del stock
        pedido = guardar_pedido(
            perez,
            gerente,
            [(tornillos, 20, Decimal("19000.00")), (martillo, 5, Decimal("21000.00"))],
        )

        llegada.confirmar(navegador, pedido.pk)

        log = el_log("Llegada de pedido")
        assert de(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["pedido"]["estado_pedido"], despues["pedido"]["estado_pedido"]) == (
            "Pendiente",
            "Recibido",
        )
        assert despues["pedido"]["fecha_hora_finalizacion"] == "2026-11-22T10:00:00-03:00"
        assert antes["producto"] == {
            "cod_producto": "TOR001",
            "nombre": "Caja de tornillos 6x40",
            "cant_stock": "7.00",
            "estado_stock": "Stock bajo",
        }
        assert despues["producto"] == {
            "cod_producto": "TOR001",
            "nombre": "Caja de tornillos 6x40",
            "cant_stock": "27.00",
            "estado_stock": "Stock ideal",
        }
        assert (antes["producto 2"]["cant_stock"], despues["producto 2"]["cant_stock"]) == (
            "3.00",
            "8.00",
        )

    def test_el_rechazo_de_un_pedido(self, navegador, gerente, perez, productos):
        """[CP-2132]"""
        pedido = guardar_pedido(perez, gerente, [(productos["tornillos"], 20, Decimal("19000.00"))])

        rechazo.rechazar(navegador, pedido.pk, "Otro", "Llegaron tornillos de otra medida")

        log = el_log("Rechazo de pedido")
        assert de(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["pedido"]["estado_pedido"], antes["pedido"]["razon_rechazo"]) == (
            "Pendiente",
            "",
        )
        assert (despues["pedido"]["estado_pedido"], despues["pedido"]["razon_rechazo"]) == (
            "Rechazado",
            "Otro",
        )
        assert despues["pedido"]["aclaracion_rechazo"] == "Llegaron tornillos de otra medida"
        assert set(antes) == set(despues) == {"pedido"}
