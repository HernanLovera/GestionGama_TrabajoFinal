"""
Pruebas del comando que carga las ventas y las reservas de ejemplo — Gestión
Gama.

Pruebas de integración: ejecutan poblar_ventas sobre la base de prueba,
después de poblar_inventario (una parte del catálogo), poblar_descuentos y
poblar_clientes, con la gerente creada, y verifican las cantidades fijas y las
reglas de cada venta, anulación y reserva. Los datos se sortean con una semilla
fija: no se compara cada valor sorteado.

Fuentes: las decisiones del autor D-1091 a D-1097
(docs/general/pruebas/PRUEBAS_datos_de_ventas.md), con D-1053 y D-1054 de ventas.
"""

from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from io import StringIO

import pytest
from django.core.management import CommandError, call_command
from django.utils import timezone

from apps.clientes.models import Cliente
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Descuento
from apps.informes.models import InformeVenta
from apps.inventario.models import Producto
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas.models import HistorialDescuento, ItemVenta, Reserva, Venta

LIQUIDACION = "Liquidación de invierno"
FIN = timezone.make_aware(datetime(2026, 11, 20, 19, 59, 59))
CENTAVOS = Decimal("0.01")


def ejecutar(comando, *argumentos):
    call_command(comando, *argumentos, stdout=StringIO())


def local(momento):
    return timezone.localtime(momento)


def en_horario(momento):
    """De lunes a sábado, entre las 8:00 y las 19:59."""
    momento = local(momento)
    return momento.weekday() != 6 and time(8) <= momento.time() < time(20)


def mes(momento):
    momento = local(momento)
    return (momento.year, momento.month)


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
def requisitos(gerente):
    """Una parte del inventario, los descuentos de ejemplo y los clientes."""
    ejecutar("poblar_inventario", "--cantidad", "150")
    ejecutar("poblar_descuentos")
    ejecutar("poblar_clientes")
    return gerente


@pytest.fixture
def cargado(requisitos):
    """Las ventas y las reservas de ejemplo, con el stock de antes de cargarlas."""
    stock = dict(Producto.objects.values_list("cod_producto", "cant_stock"))
    ejecutar("poblar_ventas")
    return {"gerente": requisitos, "stock": stock}


def comunes():
    return Venta.objects.filter(reserva__isnull=True)


def liquidacion():
    return DescPorPlazo.objects.get(nombre_desc=LIQUIDACION)


def aplica(descuento, dia):
    """Si el descuento por plazo se aplicaba ese día; la liquidación, como activa."""
    if descuento.nombre_desc == LIQUIDACION:
        return date(dia.year, 8, 1) <= dia <= date(dia.year, 8, 15)
    return descuento.aplica_en(dia)


def plazos_del_producto(producto, dia):
    return [
        descuento
        for descuento in DescPorPlazo.objects.filter(productos=producto)
        if aplica(descuento, dia)
    ]


def costo(item):
    """El costo del renglón con el precio de compra actual, como lo calcula el sistema."""
    producto = item.producto.obtener_inst_hija
    paquete = producto.producto_origen if producto.es_fraccionado else producto
    por_unidad = paquete.precio_compra
    if producto.es_fraccionado:
        por_unidad = paquete.precio_compra / paquete.cant_paquete
    return por_unidad * item.cantidad


def importes_coherentes(registro, items):
    assert registro.subtotal == sum(i.sub_total for i in items)
    assert registro.descuento_total == sum(i.descuento_monto for i in items)
    assert registro.precio_total == registro.subtotal - registro.descuento_total


def por_peso(producto):
    producto = producto.obtener_inst_hija
    return producto.es_fraccionado and producto.tipo_medicion == Producto.TipoMedicion.PESO


# ############################################################################
# 2. LAS VENTAS — D-1091 a D-1094
# ############################################################################


@pytest.mark.django_db
class TestPoblarVentas:
    def test_lo_que_necesita_poblar_ventas(self):
        """[CP-2004]"""
        ejecutar("poblar_inventario", "--cantidad", "150")
        ejecutar("poblar_clientes")

        def falla_con(mensaje):
            with pytest.raises(CommandError, match=mensaje):
                ejecutar("poblar_ventas")
            assert (Venta.objects.count(), Reserva.objects.count()) == (0, 0)
            assert not DescPorPlazo.objects.filter(nombre_desc=LIQUIDACION).exists()

        falla_con("No hay un usuario gerente activo.")

        crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")
        Producto.objects.update(baja=True)
        falla_con("No hay productos activos con precio: ejecute poblar_inventario.")

        Producto.objects.update(baja=False)
        Cliente.objects.all().delete()
        falla_con("No hay clientes activos: ejecute poblar_clientes.")

    def test_las_ventas_cargadas(self, cargado):
        """[CP-2005]"""
        por_mes = Counter(mes(v.fecha_hora) for v in comunes())
        assert por_mes == {
            (2026, 5): 50,
            (2026, 6): 50,
            (2026, 7): 50,
            (2026, 8): 50,
            (2026, 9): 50,
            (2026, 10): 50,
            (2026, 11): 33,
        }
        assert comunes().count() == 333
        metodos = set()
        for venta in comunes().prefetch_related("items__producto"):
            items = list(venta.items.all())
            assert venta.usuario == cargado["gerente"]
            assert (venta.cliente, venta.comentario) == (None, None)
            assert date(2026, 5, 1) <= local(venta.fecha_hora).date() <= date(2026, 11, 20)
            assert en_horario(venta.fecha_hora)
            assert 1 <= len(items) <= 5
            assert len({i.producto_id for i in items}) == len(items)
            for item in items:
                producto = item.producto.obtener_inst_hija
                assert item.precio_unit == producto.precio_venta
                if por_peso(item.producto):
                    assert Decimal("0.5") <= item.cantidad <= 5
                    assert item.cantidad % Decimal("0.5") == 0
                else:
                    assert 1 <= item.cantidad <= 10 and item.cantidad % 1 == 0
            importes_coherentes(venta, items)
            diferencia = venta.precio_total - sum(costo(i) for i in items).quantize(
                CENTAVOS, rounding=ROUND_HALF_UP
            )
            assert (venta.ganancia, venta.perdida) == (
                max(diferencia, 0),
                max(-diferencia, 0),
            )
            metodos.add(venta.metodo_de_pago)
        assert metodos == {"Efectivo", "Mercado Pago"}

        todas = list(Venta.objects.order_by("fecha_hora", "pk"))
        assert [v.cod_venta for v in todas] == sorted(v.cod_venta for v in todas)
        assert dict(Producto.objects.values_list("cod_producto", "cant_stock")) == cargado["stock"]

    def test_los_descuentos_de_las_ventas(self, cargado):
        """[CP-2006]"""
        # Los renglones de las ventas de las reservas copian el descuento del día
        # de la reserva, no del de la venta: los revisa CP-2009.
        con_descuento = ItemVenta.objects.filter(
            venta__reserva__isnull=False, descuento__isnull=False
        ).count()
        comunes_items = ItemVenta.objects.filter(venta__reserva__isnull=True)
        for item in comunes_items.select_related("venta", "producto", "descuento"):
            dia = local(item.venta.fecha_hora).date()
            aplicables = plazos_del_producto(item.producto, dia)
            if item.descuento_id is None:
                assert aplicables == []
                continue
            con_descuento += 1
            assert not DescPorExpiracion.objects.filter(pk=item.descuento_id).exists()
            plazo = DescPorPlazo.objects.get(pk=item.descuento_id)
            assert plazo in aplicables
            assert item.porcentaje_desc == plazo.porcentaje_desc
            assert item.porcentaje_desc == max(d.porcentaje_desc for d in aplicables)
        assert con_descuento > 0
        assert HistorialDescuento.objects.count() == con_descuento

    def test_la_liquidacion_de_invierno(self, cargado):
        """[CP-2007]"""
        descuento = liquidacion()
        assert (
            descuento.porcentaje_desc,
            descuento.dia_inicio,
            descuento.mes_inicio,
            descuento.dia_finalizacion,
            descuento.mes_finalizacion,
            descuento.estado_desc,
            descuento.baja,
        ) == (60, 1, 8, 15, 8, Descuento.EstadoDescuento.INACTIVO, False)
        productos = list(descuento.productos.all())
        assert len(productos) == 30
        assert all(not p.obtener_inst_hija.es_fraccionado for p in productos)

        ventas = Venta.objects.filter(items__descuento=descuento).distinct()
        assert 5 <= ventas.count() <= 20
        for venta in ventas:
            assert date(2026, 8, 1) <= local(venta.fecha_hora).date() <= date(2026, 8, 15)
            [item] = venta.items.all()
            assert item.producto in productos
            assert item.porcentaje_desc == 60
            assert venta.perdida > 0 and venta.ganancia == 0


# ############################################################################
# 3. LAS ANULACIONES Y LAS RESERVAS — D-1095, D-1096
# ############################################################################


@pytest.mark.django_db
class TestAnulacionesYReservas:
    def test_las_ventas_anuladas(self, cargado):
        """[CP-2008]"""
        anuladas = Venta.objects.filter(estado="Anulada")
        assert anuladas.count() == 17
        assert not anuladas.filter(reserva__isnull=False).exists()
        razones = set()
        for venta in anuladas:
            assert venta.fecha_hora < venta.fecha_hora_anulacion <= FIN
            assert local(venta.fecha_hora_anulacion).date() - local(
                venta.fecha_hora
            ).date() <= timedelta(days=10)
            assert en_horario(venta.fecha_hora_anulacion)
            razones.add(venta.razon_anulacion)
            if venta.razon_anulacion == "Otro":
                assert venta.notas_anulacion == "Anulada a pedido del cliente."
            else:
                assert venta.notas_anulacion is None
            if venta.razon_anulacion == "Devolución":
                assert venta.perdida_anulacion == 0
            else:
                assert (
                    venta.perdida_anulacion == venta.precio_total - venta.ganancia + venta.perdida
                )
        assert razones == {"Devolución", "Mercadería defectuosa", "Otro"}

    def test_las_reservas(self, cargado):
        """[CP-2009]"""
        reservas = list(Reserva.objects.prefetch_related("items__producto"))
        por_mes = Counter(mes(r.fecha_hora_reservado) for r in reservas)
        for numero in range(5, 11):
            assert 10 <= por_mes[(2026, numero)] <= 20
        assert 7 <= por_mes[(2026, 11)] <= 13
        assert set(por_mes) == {(2026, numero) for numero in range(5, 12)}

        clientes = set(Cliente.objects.values_list("pk", flat=True))
        confirmadas = 0
        for reserva in reservas:
            items = list(reserva.items.all())
            assert reserva.cliente_id in clientes
            assert en_horario(reserva.fecha_hora_reservado)
            assert reserva.estado != "Pendiente"
            assert 1 <= len(items) <= 3
            dia = local(reserva.fecha_hora_reservado).date()
            for item in items:
                assert item.descuento_id is not None
                plazo = DescPorPlazo.objects.get(pk=item.descuento_id)
                assert plazo in plazos_del_producto(item.producto, dia)
                assert item.porcentaje_desc == plazo.porcentaje_desc
            importes_coherentes(reserva, items)
            assert reserva.fecha_hora_reservado < reserva.fecha_hora_finalizacion
            assert reserva.fecha_hora_finalizacion - reserva.fecha_hora_reservado <= timedelta(
                hours=48
            )
            if reserva.estado == "Confirmada":
                confirmadas += 1
                venta = Venta.objects.get(reserva=reserva)
                assert (venta.usuario, venta.cliente_id) == (cargado["gerente"], reserva.cliente_id)
                assert venta.fecha_hora == reserva.fecha_hora_finalizacion <= FIN
                assert sorted(v.item_reserva_id for v in venta.items.all()) == sorted(
                    i.pk for i in items
                )
                assert (venta.subtotal, venta.descuento_total, venta.precio_total) == (
                    reserva.subtotal,
                    reserva.descuento_total,
                    reserva.precio_total,
                )
            else:
                assert reserva.estado == "Anulada"
                assert not Venta.objects.filter(reserva=reserva).exists()
        assert 0.7 <= confirmadas / len(reservas) <= 0.9


# ############################################################################
# 4. VOLVER A CARGAR — D-1091, D-1097
# ############################################################################


def foto():
    """Lo cargado, para comparar dos cargas."""
    return (
        list(
            Venta.objects.order_by("cod_venta").values_list(
                "cod_venta",
                "fecha_hora",
                "estado",
                "cliente_id",
                "precio_total",
                "ganancia",
                "perdida",
                "perdida_anulacion",
                "fecha_hora_anulacion",
            )
        ),
        list(
            Reserva.objects.order_by("cod_reserva").values_list(
                "cod_reserva",
                "estado",
                "cliente_id",
                "fecha_hora_reservado",
                "fecha_hora_finalizacion",
                "precio_total",
            )
        ),
        HistorialDescuento.objects.count(),
        sorted(liquidacion().productos.values_list("cod_producto", flat=True)),
    )


@pytest.mark.django_db
class TestVolverACargar:
    def test_volver_a_cargar_y_la_semilla(self, cargado, settings, tmp_path):
        """[CP-2010]"""
        settings.MEDIA_ROOT = tmp_path
        primera = foto()
        informe = InformeVenta.generar(date(2026, 10, 1), date(2026, 10, 31))
        archivo = tmp_path / informe.archivo.name
        assert archivo.exists()
        otros_descuentos = sorted(
            Descuento.objects.exclude(nombre_desc=LIQUIDACION).values_list("pk", flat=True)
        )
        clientes = sorted(Cliente.objects.values_list("pk", flat=True))

        with pytest.raises(CommandError, match="Ya hay ventas o reservas cargadas: use --limpiar."):
            ejecutar("poblar_ventas")
        assert foto() == primera
        assert InformeVenta.objects.count() == 1

        ejecutar("poblar_ventas", "--limpiar")
        assert InformeVenta.objects.count() == 0
        assert not archivo.exists()
        assert foto() == primera
        assert dict(Producto.objects.values_list("cod_producto", "cant_stock")) == cargado["stock"]
        assert (
            sorted(Descuento.objects.exclude(nombre_desc=LIQUIDACION).values_list("pk", flat=True))
            == otros_descuentos
        )
        assert sorted(Cliente.objects.values_list("pk", flat=True)) == clientes
