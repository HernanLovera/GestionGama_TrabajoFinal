"""
Pruebas de la orden de pago de Mercado Pago — Gestión Gama.

Pruebas unitarias del modelo (paso 8 del plan): crear la orden apartando el
stock y los lotes, aprobarla registrando la venta con lo cobrado, rechazarla,
cancelarla y vencerla devolviendo el stock y los lotes, el límite del plazo, que
armar y crear venzan primero las órdenes pasadas de plazo, el punto de contacto
y las operaciones simultáneas.

Fuentes: CU-76 (secuencia alternativa 6 y excepción 10), RF-12, RNF-17, el DSS de
CU-76 (confirmarPago) y las decisiones del autor D-302, D-336, D-337 y D-366 a
D-373.

Los nombres de la tabla y de sus operaciones (OrdenPago.crear, aprobar,
terminar, vencer_pendientes), de sus datos y de los códigos de error
(orden_no_pendiente, orden_vencida) se definen con estas pruebas. Lo que la
orden guarda como JSON se lee así: lo cargado, como pares [código, cantidad];
los items, con los datos de cada item como texto (los mismos que compara
registrar), y los lotes apartados, por código del producto, como pares [fecha
de vencimiento ISO, cantidad].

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
from apps.ventas.servicios import producto_en_cobro_pendiente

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
    def test_aparta_el_stock_y_guarda_sus_datos(self, cajero, productos):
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
        assert [
            (
                item["cod_producto"],
                d(item["cantidad"]),
                int(item["porcentaje_desc"]),
                d(item["precio_total"]),
            )
            for item in orden.items
        ] == [
            ("TOR001", 2, 20, d("358.40")),
            ("LAT001", 6, 30, d("940.80")),
            ("LAT001", 4, 0, d("896.00")),
            ("CEM001F", d("2.5"), 0, d("224.00")),
        ]
        assert [(codigo, d(cantidad)) for codigo, cantidad in orden.cargas] == LA_ORDEN
        assert {
            codigo: [(date.fromisoformat(fecha), d(cantidad)) for fecha, cantidad in apartados]
            for codigo, apartados in orden.lotes.items()
        } == {"LAT001": [(date(2026, 10, 30), 6), (date(2026, 12, 6), 4)]}
        assert stock_inicial() == (38, 6, d("47.5"))
        assert lotes() == [(6, date(2026, 12, 6))]
        productos.liquidacion.refresh_from_db()
        assert productos.liquidacion.estado_desc == "Inactivo"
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
        assert stock("TOR001") == 38


def datos_orden(usuario, **cambios):
    """Datos válidos de una orden pendiente sin items, para las reglas del modelo."""
    datos = {
        "clave_cobro": CLAVE,
        "usuario": usuario,
        "estado": "Pendiente",
        "comentario": None,
        "cargas": [],
        "items": [],
        "lotes": {},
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


class TestReposicionAlCrear:
    def test_crear_inicia_la_reposicion(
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

        assert stock("TOR001") == 9
        # La consulta automática real, a Pérez, por la cantidad de reposición.
        consulta = Consulta.objects.get()
        assert consulta.es_automatica is True
        assert [
            (r.proveedor, r.items.get().producto.cod_producto) for r in consulta.respuestas.all()
        ] == [(perez, "TOR001")]

        with django_capture_on_commit_callbacks(execute=True):
            orden.terminar("Cancelada")

        assert stock("TOR001") == 40
        # La consulta sigue registrada y no se registra otra.
        assert list(Consulta.objects.all()) == [consulta]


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
        assert set(segunda["error"].message_dict) == {"LAT001"}
        assert OrdenPago.objects.count() == 1
        assert stock("LAT001") == 0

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
        assert stock_inicial() == (38, 6, d("47.5"))
        assert lotes() == [(6, date(2026, 12, 6))]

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
        assert stock_inicial() == (38, 6, d("47.5"))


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
    def test_devuelve_el_stock_y_los_lotes(self, productos, orden, estado):
        """[CP-725]"""
        orden.terminar(estado)

        orden = leer(orden)
        assert (orden.estado, orden.venta) == (estado, None)
        assert stock_inicial() == (40, 16, 50)
        assert lotes() == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]
        productos.liquidacion.refresh_from_db()
        assert productos.liquidacion.estado_desc == "Activo"
        assert not Venta.objects.exists()
        assert not HistorialDescuento.objects.exists()

    def test_cancelar_dos_veces_devuelve_una_vez(self, orden):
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
        assert stock_inicial() == (38, 6, d("47.5"))

    def test_un_lote_que_vence_durante_la_espera(self, reloj, cajero, datos_paquete):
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
        assert stock("LAT001") == 16

        reloj.move_to(a_las(0, 1, dia=28))
        orden.terminar("Cancelada")

        assert stock("LAT001") == 20
        assert lotes() == [
            (4, date(2026, 10, 27)),
            (6, date(2026, 10, 30)),
            (10, date(2026, 12, 6)),
        ]

        Venta.armar([("LAT001", d("1"))])

        assert stock("LAT001") == 16
        assert lotes() == [(6, date(2026, 10, 30)), (10, date(2026, 12, 6))]

    def test_el_descuento_se_da_de_baja_durante_la_espera(self, productos, orden):
        """[CP-728]"""
        productos.liquidacion.dar_baja()

        orden.terminar("Cancelada")

        # Los lotes son del producto: vuelven aunque el descuento esté dado de baja.
        assert stock("LAT001") == 16
        assert lotes(descuento=productos.liquidacion) == [
            (6, date(2026, 10, 30)),
            (10, date(2026, 12, 6)),
        ]

    def test_el_descuento_se_reemplaza_durante_la_espera(self, productos, orden):
        """[CP-728]"""
        productos.liquidacion.dar_baja()
        # El nuevo descuento conoce el lote que LAT001 ya tiene (el B, con 6).
        nuevo = DescPorExpiracion.crear("Liquidación 2", 30, 5, productos.latex)
        assert lotes(descuento=nuevo) == [(6, date(2026, 12, 6))]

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

        assert esperaba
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
        assert stock("TOR001") == 37

        reloj.move_to(a_las(10, 34, 59))
        OrdenPago.vencer_pendientes()
        assert [leer(o).estado for o in (x, y, z)] == ["Pendiente", "Pendiente", "Cancelada"]
        assert stock("TOR001") == 37

        reloj.move_to(a_las(10, 35))
        OrdenPago.vencer_pendientes()
        assert [leer(o).estado for o in (x, y, z)] == ["Vencida", "Pendiente", "Cancelada"]
        assert stock("TOR001") == 39

        reloj.move_to(a_las(10, 37))
        OrdenPago.vencer_pendientes()
        assert [leer(o).estado for o in (x, y, z)] == ["Vencida", "Vencida", "Cancelada"]
        assert stock("TOR001") == 40

    @pytest.mark.parametrize(
        "armar_o_crear", ["armar", "crear"], ids=["armar_la_venta", "crear_la_orden"]
    )
    def test_armar_y_crear_vencen_primero(self, reloj, cajero, productos, armar_o_crear):
        """[CP-731]"""
        vieja = OrdenPago.crear(cajero, [("TOR001", d("38"))], "")
        assert stock("TOR001") == 2
        reloj.move_to(a_las(10, 36))

        if armar_o_crear == "armar":
            _, items = Venta.armar([("TOR001", d("40"))])
            assert sum(item.cantidad for item in items) == 40
            assert stock("TOR001") == 40
        else:
            OrdenPago.crear(cajero, [("TOR001", d("40"))], "")
            assert stock("TOR001") == 0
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

    @pytest.mark.parametrize("bloqueado", ["la_orden", "un_producto"])
    def test_saltea_lo_bloqueado_sin_esperar(self, reloj, cajero, orden, bloqueado):
        """[CP-730]"""
        reloj.move_to(a_las(10, 36))
        if bloqueado == "la_orden":
            hilo, soltar = self.bloquear_en_otra_conexion(
                lambda: OrdenPago.objects.select_for_update().get(pk=orden.pk)
            )
        else:
            hilo, soltar = self.bloquear_en_otra_conexion(
                lambda: Producto.objects.select_for_update().get(cod_producto="TOR001")
            )

        try:
            vencer, salida = en_otra_conexion(OrdenPago.vencer_pendientes)
            vencer.join(timeout=5)
            termino = not vencer.is_alive()
            estado = leer(orden).estado
        finally:
            soltar.set()
            hilo.join(timeout=30)
            vencer.join(timeout=30)

        assert termino
        assert "error" not in salida
        assert estado == "Pendiente"
        assert stock("TOR001") == 38

        OrdenPago.vencer_pendientes()

        assert leer(orden).estado == "Vencida"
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
        assert stock("TOR001") == 38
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
