"""
Pruebas de la orden de pago de Mercado Pago — Gestión Gama.

Pruebas unitarias del modelo: crear la orden apartando las unidades de forma
pasiva (el stock no baja; los items y los lotes de las unidades con descuento
por expiración quedan en la orden), aprobarla descontando el stock y
registrando la venta con lo cobrado, rechazarla, cancelarla y vencerla sin
cambiar el stock, el límite del plazo, que armar y crear venzan primero las
órdenes pasadas de plazo, el punto de contacto y las operaciones simultáneas.

Fuentes: CU-76 (secuencia alternativa 6 y excepción 10), RF-12, RNF-17, el DSS de
CU-76 (confirmarPago) y las decisiones del autor D-302, D-336, D-337, D-366 a
D-373 y D-1301 a D-1310.

Los nombres de la tabla y de sus operaciones (OrdenPago.crear, aprobar,
terminar, vencer_pendientes), de sus datos y de los códigos de error
(orden_no_pendiente, orden_vencida) se definen con estas pruebas. Los items de
la orden son `ItemOrdenPago` (`orden.items`) y los lotes de cada item,
`LoteOrdenPago` (`item.lotes`).

La hora se congela: la de referencia es el martes 27/10/2026 a las 10:30 (hora
local) y el plazo del cobro, 5 minutos. La reposición automática se simula
(D-43); descuentos, lotes e inventario son reales.
"""

import logging
import threading
import uuid
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from celery.schedules import crontab
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.ventas.models import HistorialDescuento, OrdenPago, Venta
from apps.ventas.servicios import (
    producto_en_cobro_pendiente,
    unidades_en_cobro,
    unidades_en_cobro_por_lote,
)

from .conftest import datos_venta, momento
from .test_registro import en_otra_conexion

AHORA = "2026-10-27 13:30:00"  # 10:30 en la hora local (UTC-3)
LA_ORDEN = [("TOR001", Decimal("2")), ("LAT001", Decimal("10")), ("CEM001F", Decimal("2.5"))]
CLAVE = uuid.UUID("6f1c0e0a-0000-4000-8000-000000000001")


def d(valor):
    return Decimal(valor)


def a_las(hora, minuto, segundo=0, dia=27):
    """La hora local de octubre de 2026, para mover el reloj."""
    return momento(dia, hora, minuto) + timedelta(seconds=segundo)


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def lotes(codigo="LAT001", descuento=None):
    """Los lotes del descuento (por defecto, el vigente del producto) como (cantidad, fecha)."""
    descuento = descuento or DescPorExpiracion.objects.get(
        producto__cod_producto=codigo, baja=False
    )
    return [(lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()]


def leer(orden):
    """La orden, leída otra vez de la base."""
    return OrdenPago.objects.get(pk=orden.pk)


def codigos(error):
    return [e.code for e in error.error_list]


def stock_inicial():
    return (stock("TOR001"), stock("LAT001"), stock("CEM001F"))


def en_cobro(codigo):
    """Las unidades del producto en los cobros pendientes."""
    return unidades_en_cobro(Producto.objects.get(cod_producto=codigo))


def en_cobro_inicial():
    return (en_cobro("TOR001"), en_cobro("LAT001"), en_cobro("CEM001F"))


@pytest.fixture(autouse=True)
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def productos(datos_paquete):
    """
    TOR001 (precio de compra 100,00, venta 224,00, stock 40, umbral 10) con
    "Primavera" (20 %); CEM001F (89,60 el kg, 50 kg) de la bolsa CEM001 (1000,00);
    LAT001 (100,00, venta 224,00, stock 16) con "Liquidación látex" (30 %, 5
    días): lote A de 6 (30/10/2026) y lote B de 10 (06/12/2026).
    """
    tornillo = ProductoEmpaquetado.crear(**dict(datos_paquete, precio_compra=d("100.00")))
    primavera = DescPorPlazo.crear([tornillo], "Primavera", 20, 21, 9, 20, 12)
    bolsa = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=d("25"),
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=d("12"),
            umbral_minimo=5,
        )
    )
    bolsa.fraccionar(2)
    latex = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Látex interior 4 L",
            cod_producto="LAT001",
            es_expirable=True,
            precio_compra=d("100.00"),
            cant_stock=d("16"),
        )
    )
    liquidacion = DescPorExpiracion.crear("Liquidación látex", 30, 5, latex)
    liquidacion.producto.cargar_lotes(
        [(d("6"), date(2026, 10, 30)), (d("10"), date(2026, 12, 6))], fecha=date(2026, 10, 27)
    )
    return SimpleNamespace(
        tornillo=tornillo, primavera=primavera, latex=latex, liquidacion=liquidacion
    )


@pytest.fixture
def orden(cajero, productos):
    """La orden de cajero1 de las 10:30: 2 TOR001, 10 LAT001 y 2,5 kg de CEM001F."""
    return OrdenPago.crear(cajero, LA_ORDEN, "Retira en mostrador")


# ############################################################################
# 15. CREAR LA ORDEN DE PAGO — CU-76 secuencia alternativa 6, D-366, D-367
# ############################################################################


class TestCrearLaOrden:
    def test_aparta_las_unidades_y_guarda_sus_datos(self, cajero, productos):
        """[CP-713]"""
        orden = leer(OrdenPago.crear(cajero, LA_ORDEN, "Retira en mostrador"))

        assert (orden.estado, orden.usuario, orden.comentario) == (
            "Pendiente",
            cajero,
            "Retira en mostrador",
        )
        assert isinstance(orden.clave_cobro, uuid.UUID)
        assert orden.fecha_hora_creacion == momento(27, 10, 30)
        assert orden.fecha_hora_vencimiento == momento(27, 10, 35)
        assert orden.precio_total == d("2419.20")
        assert orden.venta is None
        items = list(orden.items.order_by("pk"))
        assert [
            (item.cod_producto, item.cantidad, item.porcentaje_desc, item.precio_total)
            for item in items
        ] == [
            ("TOR001", 2, 20, d("358.40")),
            ("LAT001", 6, 30, d("940.80")),
            ("LAT001", 4, 0, d("896.00")),
            ("CEM001F", d("2.5"), 0, d("224.00")),
        ]
        # Solo el item con descuento por expiración ocupa un lote.
        assert [
            [(lote.fecha_expiracion_lote, lote.cantidad) for lote in item.lotes.all()]
            for item in items
        ] == [[], [(date(2026, 10, 30), 6)], [], []]
        # El stock no baja: las unidades quedan en cobro.
        assert stock_inicial() == (40, 16, 50)
        assert lotes() == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]
        productos.liquidacion.refresh_from_db()
        assert productos.liquidacion.estado_desc == "Activo"
        assert en_cobro_inicial() == (2, 10, d("2.5"))
        assert unidades_en_cobro_por_lote(productos.latex) == {date(2026, 10, 30): 6}
        assert not Venta.objects.exists()
        assert not HistorialDescuento.objects.exists()

    @pytest.mark.parametrize(
        "cargas, comentario, dato",
        [
            ([], "", "productos"),
            ([("XXX999", d("1"))], "", "XXX999"),
            ([("LAT001", d("17"))], "", "LAT001"),
            ([("TOR001", d("1.5"))], "", "TOR001"),
            ([("TOR001", d("2"))], "x" * 201, "comentario"),
        ],
        ids=["sin_productos", "inexistente", "sin_stock", "cantidad", "comentario"],
    )
    def test_con_errores_no_aparta_nada(self, cajero, productos, cargas, comentario, dato):
        """[CP-714]"""
        with pytest.raises(ValidationError) as error:
            OrdenPago.crear(cajero, cargas, comentario)

        assert dato in error.value.message_dict
        if dato == "LAT001":
            assert "16" in " ".join(error.value.message_dict["LAT001"])
        assert not OrdenPago.objects.exists()
        assert stock_inicial() == (40, 16, 50)
        assert lotes() == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]

    def test_sin_comentario(self, cajero, productos):
        """[CP-713] paso 2"""
        orden = leer(OrdenPago.crear(cajero, [("TOR001", d("2"))], ""))

        assert (orden.estado, orden.comentario) == ("Pendiente", None)
        assert stock("TOR001") == 40


def datos_orden(usuario, **cambios):
    """Datos válidos de una orden pendiente sin items, para las reglas del modelo."""
    datos = {
        "clave_cobro": CLAVE,
        "usuario": usuario,
        "estado": "Pendiente",
        "comentario": None,
        "precio_total": d("100.00"),
        "fecha_hora_creacion": momento(27, 10, 30),
        "fecha_hora_vencimiento": momento(27, 10, 35),
        "venta": None,
    }
    datos.update(cambios)
    return datos


class TestDatosDeLaOrden:
    @pytest.mark.parametrize(
        "cambios, dato",
        [
            ({"estado": "Pagada"}, "estado"),
            ({"estado": "Aprobada"}, "venta"),
            ({"precio_total": d("-0.01")}, "precio_total"),
        ],
        ids=["estado", "aprobada_sin_venta", "total_negativo"],
    )
    def test_reglas_de_una_fila(self, cajero, cambios, dato):
        """[CP-715]"""
        orden = OrdenPago(**datos_orden(cajero, **cambios))
        with pytest.raises(ValidationError) as error:
            orden.full_clean()
        assert dato in error.value.message_dict

        with pytest.raises(IntegrityError), transaction.atomic():
            OrdenPago.objects.create(**datos_orden(cajero, **cambios))

    def test_venta_solo_en_una_orden_aprobada(self, cajero):
        """[CP-715]"""
        venta = Venta.objects.create(**datos_venta(cajero))
        orden = OrdenPago(**datos_orden(cajero, venta=venta))
        with pytest.raises(ValidationError) as error:
            orden.full_clean()
        assert "venta" in error.value.message_dict

        with pytest.raises(IntegrityError), transaction.atomic():
            OrdenPago.objects.create(**datos_orden(cajero, venta=venta))
        OrdenPago(**datos_orden(cajero, estado="Aprobada", venta=venta)).full_clean()

    def test_clave_unica_y_total_cero(self, cajero):
        """[CP-715]"""
        OrdenPago.objects.create(**datos_orden(cajero))

        repetida = OrdenPago(**datos_orden(cajero))
        with pytest.raises(ValidationError) as error:
            repetida.full_clean()
        assert "clave_cobro" in error.value.message_dict
        with pytest.raises(IntegrityError), transaction.atomic():
            OrdenPago.objects.create(**datos_orden(cajero))

        cero = datos_orden(cajero, clave_cobro=uuid.uuid4(), precio_total=d("0.00"))
        OrdenPago(**cero).full_clean()
        OrdenPago.objects.create(**cero)


class TestReposicionAlAprobar:
    def test_la_reposicion_se_inicia_al_aprobar(
        self, cajero, productos, django_capture_on_commit_callbacks
    ):
        """[CP-716]"""
        from apps.proveedores.models import CatalogoPrecios, Consulta, Proveedor

        perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
        CatalogoPrecios.objects.create(proveedor=perez).items.create(
            cod_prod_prov="T-40",
            nombre_producto="Tornillos 6x40",
            cod_producto="TOR001",
            precio_compra=Decimal("900.00"),
        )
        with django_capture_on_commit_callbacks(execute=True):
            orden = OrdenPago.crear(cajero, [("TOR001", d("31"))], "")

        # Crear no descuenta el stock ni inicia la reposición.
        assert stock("TOR001") == 40
        assert not Consulta.objects.exists()

        with django_capture_on_commit_callbacks(execute=True):
            orden.aprobar()

        assert stock("TOR001") == 9
        # La consulta automática real, a Pérez, por la cantidad de reposición.
        consulta = Consulta.objects.get()
        assert consulta.es_automatica is True
        assert [
            (r.proveedor, r.items.get().producto.cod_producto) for r in consulta.respuestas.all()
        ] == [(perez, "TOR001")]

    def test_cancelar_no_inicia_la_reposicion(
        self, cajero, productos, django_capture_on_commit_callbacks
    ):
        """[CP-716] paso 3"""
        from apps.proveedores.models import Consulta

        with django_capture_on_commit_callbacks(execute=True):
            OrdenPago.crear(cajero, [("TOR001", d("31"))], "").terminar("Cancelada")

        assert stock("TOR001") == 40
        assert not Consulta.objects.exists()


@pytest.mark.django_db(transaction=True)
class TestOrdenesSimultaneas:
    def test_dos_ordenes_de_la_ultima_unidad(self, cajero, productos):
        """[CP-717]"""
        with transaction.atomic():
            OrdenPago.crear(cajero, [("LAT001", d("16"))], "")
            hilo, segunda = en_otra_conexion(
                lambda: OrdenPago.crear(cajero, [("LAT001", d("1"))], "")
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].message_dict == {
            "LAT001": [
                "No hay stock suficiente: hay 0 disponibles para vender y 16 en un cobro pendiente."
            ]
        }
        assert OrdenPago.objects.count() == 1
        assert stock("LAT001") == 16

    def test_una_orden_espera_a_una_venta_en_efectivo(self, cajero, productos):
        """[CP-717]"""
        _, items = Venta.armar([("TOR001", d("40"))])

        with transaction.atomic():
            Venta.registrar(cajero, items, "Efectivo", None)
            hilo, orden = en_otra_conexion(
                lambda: OrdenPago.crear(cajero, [("TOR001", d("1"))], "")
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(orden.get("error"), ValidationError)
        assert set(orden["error"].message_dict) == {"TOR001"}
        assert not OrdenPago.objects.exists()
        assert stock("TOR001") == 0


# ############################################################################
# 16. APROBAR LA ORDEN — CU-76 secuencia alternativa 6, RF-12, D-368, D-369
# ############################################################################


class TestAprobarLaOrden:
    def test_registra_la_venta_con_los_datos_de_la_orden(self, reloj, cajero, orden):
        """[CP-718]"""
        reloj.move_to(a_las(10, 33))

        venta = orden.aprobar()

        venta = Venta.objects.get(pk=venta.pk)
        assert (venta.cod_venta, venta.estado, venta.usuario, venta.metodo_de_pago) == (
            "VTA-00000001",
            "Exitosa",
            cajero,
            "Mercado Pago",
        )
        assert (venta.comentario, venta.fecha_hora, venta.clave_cobro) == (
            "Retira en mostrador",
            momento(27, 10, 33),
            orden.clave_cobro,
        )
        assert (venta.subtotal, venta.descuento_total, venta.precio_total) == (
            d("2912.00"),
            d("492.80"),
            d("2419.20"),
        )
        assert (venta.ganancia, venta.perdida) == (d("1119.20"), 0)
        assert [
            (i.cod_producto, i.cantidad, i.porcentaje_desc, i.precio_total)
            for i in venta.items.order_by("pk")
        ] == [
            ("TOR001", 2, 20, d("358.40")),
            ("LAT001", 6, 30, d("940.80")),
            ("LAT001", 4, 0, d("896.00")),
            ("CEM001F", d("2.5"), 0, d("224.00")),
        ]
        assert [
            (e.nombre_descuento, e.cod_producto, e.cant_vendida, e.fecha_hora_registro)
            for e in HistorialDescuento.objects.order_by("pk")
        ] == [
            ("Primavera", "TOR001", 2, momento(27, 10, 33)),
            ("Liquidación látex", "LAT001", 6, momento(27, 10, 33)),
        ]
        orden = leer(orden)
        assert (orden.estado, orden.venta) == ("Aprobada", venta)
        # Al aprobar se descuenta: las 6 con 30 %, de su lote (el A se termina);
        # las otras 4, del lote B.
        assert stock_inicial() == (38, 6, d("47.5"))
        assert lotes() == [(6, date(2026, 12, 6))]
        liquidacion = DescPorExpiracion.objects.get(nombre_desc="Liquidación látex")
        assert liquidacion.estado_desc == "Inactivo"
        assert en_cobro_inicial() == (0, 0, 0)

    def test_con_los_precios_de_la_orden_aunque_cambien(self, reloj, cajero, productos, orden):
        """[CP-719]"""
        productos.primavera.modificar("Primavera", 25)
        tornillo = productos.tornillo
        tornillo.refresh_from_db()
        tornillo.modificar(
            nombre=tornillo.nombre,
            marca=tornillo.marca,
            modelo=tornillo.modelo,
            categoria=tornillo.categoria,
            tamano=tornillo.tamano,
            precio_compra=d("120.00"),
            cant_reposicion=tornillo.cant_reposicion,
        )
        reloj.move_to(a_las(10, 33))

        venta = Venta.objects.get(pk=orden.aprobar().pk)

        assert venta.precio_total == d("2419.20")
        item = venta.items.get(cod_producto="TOR001")
        assert (item.precio_unit, item.porcentaje_desc, item.precio_total) == (
            d("224.00"),
            20,
            d("358.40"),
        )
        assert venta.ganancia == d("1079.20")
        assert HistorialDescuento.objects.get(cod_producto="TOR001").porcentaje_desc == 20

    @pytest.mark.parametrize("estado", ["Aprobada", "Rechazada", "Cancelada", "Vencida"])
    def test_una_orden_que_no_esta_pendiente(self, cajero, orden, estado):
        """[CP-720]"""
        if estado == "Aprobada":
            orden.aprobar()
        else:
            orden.terminar(estado)
        antes = (Venta.objects.count(), stock_inicial(), lotes())

        with pytest.raises(ValidationError) as error:
            orden.aprobar()

        assert codigos(error.value) == ["orden_no_pendiente"]
        assert "La orden de pago ya no está pendiente." in error.value.messages
        assert (Venta.objects.count(), stock_inicial(), lotes()) == antes
        assert leer(orden).estado == estado

    @pytest.mark.parametrize("segundo, aprobada", [(59, True), (60, False)])
    def test_limite_del_plazo(self, reloj, cajero, orden, segundo, aprobada):
        """[CP-721]"""
        reloj.move_to(a_las(10, 34, segundo))

        if aprobada:
            orden.aprobar()
            assert leer(orden).estado == "Aprobada"
            assert Venta.objects.count() == 1
            return

        with pytest.raises(ValidationError) as error:
            orden.aprobar()
        assert codigos(error.value) == ["orden_vencida"]
        assert "El pago no se confirmó dentro del plazo." in error.value.messages
        assert leer(orden).estado == "Vencida"
        assert not Venta.objects.exists()
        assert stock_inicial() == (40, 16, 50)
        assert lotes() == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]

    def test_si_el_registro_falla_sigue_pendiente(self, cajero, orden):
        """[CP-722]"""
        with patch.object(
            HistorialDescuento,
            "registrar_entrada_desc",
            side_effect=RuntimeError("Falla del historial"),
        ):
            with pytest.raises(RuntimeError):
                orden.aprobar()

        assert not Venta.objects.exists()
        assert not HistorialDescuento.objects.exists()
        orden = leer(orden)
        assert (orden.estado, orden.venta) == ("Pendiente", None)
        assert stock_inicial() == (40, 16, 50)
        assert en_cobro_inicial() == (2, 10, d("2.5"))


@pytest.mark.django_db(transaction=True)
class TestAprobacionesSimultaneas:
    def test_dos_aprobaciones_de_la_misma_orden(self, cajero, orden):
        """[CP-723]"""
        with transaction.atomic():
            orden.aprobar()
            hilo, segunda = en_otra_conexion(lambda: leer(orden).aprobar())
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert codigos(segunda["error"]) == ["orden_no_pendiente"]
        assert Venta.objects.count() == 1
        assert leer(orden).venta == Venta.objects.get()
        # El stock se descuenta una sola vez.
        assert stock_inicial() == (38, 6, d("47.5"))

    @pytest.mark.parametrize("primera", ["aprobar", "cancelar"])
    def test_aprobacion_y_cancelacion(self, cajero, orden, primera):
        """[CP-724]"""
        operaciones = {
            "aprobar": lambda o: o.aprobar(),
            "cancelar": lambda o: o.terminar("Cancelada"),
        }
        segunda_operacion = "cancelar" if primera == "aprobar" else "aprobar"

        with transaction.atomic():
            operaciones[primera](orden)
            hilo, segunda = en_otra_conexion(lambda: operaciones[segunda_operacion](leer(orden)))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert codigos(segunda["error"]) == ["orden_no_pendiente"]
        if primera == "aprobar":
            assert leer(orden).estado == "Aprobada"
            assert Venta.objects.count() == 1
            assert stock_inicial() == (38, 6, d("47.5"))
        else:
            assert leer(orden).estado == "Cancelada"
            assert not Venta.objects.exists()
            assert stock_inicial() == (40, 16, 50)


# ############################################################################
# 17. RECHAZAR, CANCELAR Y VENCER LA ORDEN — CU-76 excepción 10, RNF-17,
#     D-370, D-371
# ############################################################################


class TestTerminarLaOrden:
    @pytest.mark.parametrize("estado", ["Rechazada", "Cancelada"])
    def test_deja_libres_las_unidades_sin_cambiar_el_stock(self, productos, orden, estado):
        """[CP-725]"""
        orden.terminar(estado)

        orden = leer(orden)
        assert (orden.estado, orden.venta) == (estado, None)
        assert stock_inicial() == (40, 16, 50)
        assert lotes() == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]
        productos.liquidacion.refresh_from_db()
        assert productos.liquidacion.estado_desc == "Activo"
        assert en_cobro_inicial() == (0, 0, 0)
        assert unidades_en_cobro_por_lote(productos.latex) == {}
        assert not Venta.objects.exists()
        assert not HistorialDescuento.objects.exists()

    def test_cancelar_dos_veces(self, orden):
        """[CP-726]"""
        orden.terminar("Cancelada")

        with pytest.raises(ValidationError) as error:
            leer(orden).terminar("Cancelada")

        assert codigos(error.value) == ["orden_no_pendiente"]
        assert stock_inicial() == (40, 16, 50)

    def test_una_orden_aprobada_no_se_vence(self, orden):
        """[CP-726]"""
        orden.aprobar()

        with pytest.raises(ValidationError) as error:
            leer(orden).terminar("Vencida")

        assert codigos(error.value) == ["orden_no_pendiente"]
        assert leer(orden).estado == "Aprobada"
        assert stock_inicial() == (38, 6, d("47.5"))

    @pytest.mark.parametrize("estado", ["Aprobada", "Pendiente", "Pagada"])
    def test_solo_los_estados_de_terminar(self, orden, estado):
        """[CP-726]"""
        with pytest.raises(ValidationError):
            orden.terminar(estado)

        assert leer(orden).estado == "Pendiente"
        assert stock_inicial() == (40, 16, 50)
        assert en_cobro_inicial() == (2, 10, d("2.5"))

    def test_un_lote_apartado_que_vence_durante_la_espera(self, reloj, cajero, datos_paquete):
        """[CP-727]"""
        reloj.move_to(a_las(23, 58))
        latex = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Látex interior 4 L",
                cod_producto="LAT001",
                es_expirable=True,
                precio_compra=d("100.00"),
                cant_stock=d("20"),
            )
        )
        DescPorExpiracion.crear("Liquidación látex", 30, 5, latex).producto.cargar_lotes(
            [
                (d("4"), date(2026, 10, 27)),
                (d("6"), date(2026, 10, 30)),
                (d("10"), date(2026, 12, 6)),
            ],
            fecha=date(2026, 10, 27),
        )
        orden = OrdenPago.crear(cajero, [("LAT001", d("4"))], "")
        item = orden.items.get()
        assert (item.porcentaje_desc, item.cantidad) == (30, 4)
        assert [(lote.fecha_expiracion_lote, lote.cantidad) for lote in item.lotes.all()] == [
            (date(2026, 10, 27), 4)
        ]
        assert stock("LAT001") == 20
        assert lotes() == [
            (4, date(2026, 10, 27)),
            (6, date(2026, 10, 30)),
            (10, date(2026, 12, 6)),
        ]

        reloj.move_to(a_las(0, 1, dia=28))
        Venta.armar([("LAT001", d("1"))])

        assert stock("LAT001") == 16
        assert lotes() == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]

        reloj.move_to(a_las(0, 2, dia=28))
        with pytest.raises(ValidationError) as error:
            orden.aprobar()

        assert error.value.messages == [
            "No hay stock suficiente para registrar la venta.",
            "LAT001: el lote del 27/10/2026 tiene 0.",
        ]
        assert not Venta.objects.exists()
        assert leer(orden).estado == "Pendiente"
        assert stock("LAT001") == 16

    def test_el_descuento_se_da_de_baja_durante_la_espera(self, productos, orden):
        """[CP-728]"""
        productos.liquidacion.dar_baja()

        orden.terminar("Cancelada")

        # Los lotes son del producto: no cambian aunque el descuento esté dado de baja.
        assert leer(orden).estado == "Cancelada"
        assert stock("LAT001") == 16
        assert lotes(descuento=productos.liquidacion) == [
            (6, date(2026, 10, 30)),
            (10, date(2026, 12, 6)),
        ]

    def test_el_descuento_se_reemplaza_durante_la_espera(self, productos, orden):
        """[CP-728]"""
        productos.liquidacion.dar_baja()
        # El nuevo descuento conoce los lotes que LAT001 ya tiene.
        nuevo = DescPorExpiracion.crear("Liquidación 2", 30, 5, productos.latex)
        assert lotes(descuento=nuevo) == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]
        assert nuevo.estado_desc == "Activo"

        orden.terminar("Cancelada")

        assert stock("LAT001") == 16
        assert lotes(descuento=nuevo) == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]


@pytest.mark.django_db(transaction=True)
class TestCancelarYVenderSimultaneos:
    def test_cancelar_espera_a_una_venta_del_mismo_producto(self, cajero, orden):
        """[CP-760]"""
        _, items = Venta.armar([("TOR001", d("3"))])

        with transaction.atomic():
            Venta.registrar(cajero, items, "Efectivo", None)
            hilo, cancelacion = en_otra_conexion(lambda: leer(orden).terminar("Cancelada"))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        # Cancelar no bloquea los productos: termina sin esperar a la venta.
        assert not esperaba
        assert "error" not in cancelacion
        assert leer(orden).estado == "Cancelada"
        assert Venta.objects.count() == 1
        assert stock_inicial() == (37, 16, 50)


class TestVencerLasOrdenes:
    def test_vence_solo_las_pasadas_de_plazo(self, reloj, cajero, productos):
        """[CP-729]"""
        reloj.move_to(a_las(10, 20))
        z = OrdenPago.crear(cajero, [("TOR001", d("1"))], "")
        z.terminar("Cancelada")
        reloj.move_to(a_las(10, 30))
        x = OrdenPago.crear(cajero, [("TOR001", d("2"))], "")
        reloj.move_to(a_las(10, 32))
        y = OrdenPago.crear(cajero, [("TOR001", d("1"))], "")
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 3)

        reloj.move_to(a_las(10, 34, 59))
        OrdenPago.vencer_pendientes()
        assert [leer(o).estado for o in (x, y, z)] == ["Pendiente", "Pendiente", "Cancelada"]
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 3)

        reloj.move_to(a_las(10, 35))
        OrdenPago.vencer_pendientes()
        assert [leer(o).estado for o in (x, y, z)] == ["Vencida", "Pendiente", "Cancelada"]
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 1)

        reloj.move_to(a_las(10, 37))
        OrdenPago.vencer_pendientes()
        assert [leer(o).estado for o in (x, y, z)] == ["Vencida", "Vencida", "Cancelada"]
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 0)

    @pytest.mark.parametrize(
        "armar_o_crear", ["armar", "crear"], ids=["armar_la_venta", "crear_la_orden"]
    )
    def test_armar_y_crear_vencen_primero(self, reloj, cajero, productos, armar_o_crear):
        """[CP-731]"""
        vieja = OrdenPago.crear(cajero, [("TOR001", d("38"))], "")
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 38)
        reloj.move_to(a_las(10, 36))

        if armar_o_crear == "armar":
            _, items = Venta.armar([("TOR001", d("40"))])
            assert sum(item.cantidad for item in items) == 40
            assert (stock("TOR001"), en_cobro("TOR001")) == (40, 0)
        else:
            OrdenPago.crear(cajero, [("TOR001", d("40"))], "")
            assert (stock("TOR001"), en_cobro("TOR001")) == (40, 40)
        assert leer(vieja).estado == "Vencida"


@pytest.mark.django_db(transaction=True)
class TestVencerNoEspera:
    def bloquear_en_otra_conexion(self, bloquear):
        """
        Desde otra conexión, ejecuta bloquear() dentro de una transacción y la
        deja abierta hasta que se llame a soltar().
        """
        bloqueado, soltar = threading.Event(), threading.Event()

        def correr():
            try:
                with transaction.atomic():
                    bloquear()
                    bloqueado.set()
                    soltar.wait(timeout=30)
            finally:
                connection.close()

        hilo = threading.Thread(target=correr)
        hilo.start()
        assert bloqueado.wait(timeout=10)
        return hilo, soltar

    def vencer_con(self, bloquear, orden):
        """
        Vence las órdenes desde otra conexión mientras una tercera tiene algo
        bloqueado. Devuelve si terminó sin esperar, su salida y el estado de la
        orden en ese momento.
        """
        hilo, soltar = self.bloquear_en_otra_conexion(bloquear)
        try:
            vencer, salida = en_otra_conexion(OrdenPago.vencer_pendientes)
            vencer.join(timeout=5)
            termino = not vencer.is_alive()
            estado = leer(orden).estado
        finally:
            soltar.set()
            hilo.join(timeout=30)
            vencer.join(timeout=30)
        return termino, salida, estado

    def test_saltea_la_orden_bloqueada_sin_esperar(self, reloj, cajero, orden):
        """[CP-730] paso 1"""
        reloj.move_to(a_las(10, 36))

        termino, salida, estado = self.vencer_con(
            lambda: OrdenPago.objects.select_for_update().get(pk=orden.pk), orden
        )

        assert termino
        assert "error" not in salida
        assert estado == "Pendiente"
        assert en_cobro_inicial() == (2, 10, d("2.5"))
        assert stock_inicial() == (40, 16, 50)

    def test_no_necesita_bloquear_los_productos(self, reloj, cajero, orden):
        """[CP-730] paso 2"""
        reloj.move_to(a_las(10, 36))

        termino, salida, estado = self.vencer_con(
            lambda: Producto.objects.select_for_update().get(cod_producto="TOR001"), orden
        )

        assert termino
        assert "error" not in salida
        assert estado == "Vencida"
        assert stock_inicial() == (40, 16, 50)


class TestTareaDeLosVencimientos:
    def test_esta_programada_cada_minuto(self, settings):
        """[CP-732]"""
        programadas = [
            tarea
            for tarea in settings.CELERY_BEAT_SCHEDULE.values()
            if tarea["task"] == "apps.ventas.tasks.vencer_ordenes_de_pago"
        ]

        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(minute="*")

    def test_sigue_si_una_falla_y_no_anuncia(self, reloj, cajero, productos, anuncios, caplog):
        """[CP-732]"""
        from apps.ventas.tasks import vencer_ordenes_de_pago

        primera = OrdenPago.crear(cajero, [("TOR001", d("2"))], "")
        segunda = OrdenPago.crear(cajero, [("TOR001", d("2"))], "")
        reloj.move_to(a_las(10, 36))
        terminar = OrdenPago.terminar

        def falla_la_primera(orden, estado):
            if orden.pk == primera.pk:
                raise RuntimeError("La base no responde")
            return terminar(orden, estado)

        with (
            patch.object(OrdenPago, "terminar", autospec=True, side_effect=falla_la_primera),
            caplog.at_level(logging.ERROR),
        ):
            vencer_ordenes_de_pago()

        assert any(registro.levelno >= logging.ERROR for registro in caplog.records)
        assert (leer(primera).estado, leer(segunda).estado) == ("Pendiente", "Vencida")
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 2)
        assert anuncios == []


# ############################################################################
# 18. PUNTO DE CONTACTO: COBRO PENDIENTE — DEP-03, D-372
# ############################################################################


class TestProductoEnCobroPendiente:
    def test_solo_una_orden_pendiente_cuenta(self, cajero, productos):
        """[CP-733]"""
        OrdenPago.crear(cajero, [("CEM001F", d("2.5"))], "")
        OrdenPago.crear(cajero, [("TOR001", d("1"))], "").aprobar()
        for estado in ("Rechazada", "Vencida", "Cancelada"):
            OrdenPago.crear(cajero, [("TOR001", d("1"))], "").terminar(estado)
        bolsa = Producto.objects.get(cod_producto="CEM001")
        fraccionado = Producto.objects.get(cod_producto="CEM001F")
        tornillo = Producto.objects.get(cod_producto="TOR001")

        assert producto_en_cobro_pendiente(fraccionado) is True
        assert producto_en_cobro_pendiente(bolsa) is False
        assert producto_en_cobro_pendiente(tornillo) is False

        OrdenPago.crear(cajero, [("TOR001", d("1"))], "")

        assert producto_en_cobro_pendiente(tornillo) is True
