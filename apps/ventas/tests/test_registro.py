"""
Pruebas de armar y registrar la venta — Gestión Gama.

Pruebas unitarias del modelo (paso 2 del plan): armar la venta con lo cargado
(los items, el reparto entre los descuentos, los importes y los controles de
cada producto), registrarla (la venta, sus items, el stock, los lotes, la
ganancia o la pérdida y la reposición), la comparación con lo mostrado al
confirmar, los lotes vencidos y dos registros simultáneos. Paso 3: el historial
de descuentos que se registra con la venta. Paso 4: anular la venta. Paso 7:
la clave de cobro. Paso 9: si el plazo de anulación sigue vigente.

Fuentes: CU-76, CU-77, CU-100, CO-84 a CO-88, RF-12, RF-13, RNF-04, RNF-05 y
las decisiones del autor D-41, D-295, D-298, D-300 a D-308, D-310, D-313,
D-315, D-318, D-319, D-324, D-325, D-330 a D-339, D-343 a D-347, D-359 y
D-398.

Las fechas y las horas se pasan como dato. Los errores se verifican por el dato
en el que se informan (el código del producto, "productos", "metodo_de_pago" o
"comentario"), o por su código ("venta_cambiada"); del texto solo se verifica
que informe las unidades existentes. La reposición automática es la frontera
con el módulo de pedidos y se simula (D-43); descuentos y lotes son reales.
"""

import re
import threading
import uuid
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import FormulaCalculo, Producto, ProductoEmpaquetado
from apps.ventas.models import HistorialDescuento, ItemVenta, Venta

from .conftest import datos_venta, momento

HOY = date(2026, 10, 27)
A_LAS_1030 = momento(27, 10, 30)


def d(valor):
    """Decimal a partir de un texto: d("2.5")."""
    return Decimal(valor)


def resumen(items):
    """
    Los items como tuplas comparables: código, nombre, tipo, descuento (su nombre
    o None), cantidad, precio unitario, porcentaje, subtotal, monto y total.
    """
    return [
        (
            item.cod_producto,
            item.nombre_producto,
            item.tipo_producto,
            item.descuento.nombre_desc if item.descuento else None,
            item.cantidad,
            item.precio_unit,
            item.porcentaje_desc,
            item.sub_total,
            item.descuento_monto,
            item.precio_total,
        )
        for item in items
    ]


def errores(**argumentos):
    """Arma la venta, que debe rechazarse, y devuelve el error."""
    with pytest.raises(ValidationError) as error:
        Venta.armar(**argumentos)
    return error.value


def informa(error, codigo, unidades):
    """El error del producto informa las unidades existentes."""
    mensaje = " ".join(error.message_dict[codigo])
    return re.search(rf"\b{unidades}\b", mensaje) is not None


def es_venta_cambiada(error):
    """El error es el de una venta que cambió desde que se armó."""
    return [e.code for e in error.error_list] == ["venta_cambiada"]


def stock(producto):
    """El stock del producto, leído de la base."""
    return Producto.objects.get(pk=producto.pk).cant_stock


def armar_y_registrar(cajero, cargas, **argumentos):
    """Arma la venta el 27/10/2026 y la registra en efectivo, sin comentario."""
    _, items = Venta.armar(cargas, fecha=HOY)
    datos = {"metodo_de_pago": "Efectivo", "comentario": None, "fecha_hora": A_LAS_1030}
    datos.update(argumentos)
    return Venta.registrar(cajero, items, **datos)


@pytest.fixture
def tor001(datos_paquete):
    """TOR001: precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10."""
    return ProductoEmpaquetado.crear(**dict(datos_paquete, precio_compra=d("100.00")))


@pytest.fixture
def primavera(tor001):
    """Descuento por plazo "Primavera" del 20 %, del 21/09 al 20/12, sobre TOR001."""
    return DescPorPlazo.crear([tor001], "Primavera", 20, 21, 9, 20, 12)


@pytest.fixture
def cem001f(datos_paquete):
    """
    CEM001F, fraccionado por peso de la bolsa CEM001 de 25 kg (precio de compra
    1000,00): precio de venta 89,60 el kg. Se fraccionan 2 de las 12 bolsas:
    CEM001 queda con 10 y CEM001F con 50 kg.
    """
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
    _, fraccionado, _ = bolsa.fraccionar(2)
    return fraccionado


@pytest.fixture
def base(cajero, tor001, primavera, cem001f):
    """La precondición común: cajero1, TOR001 con "Primavera" y CEM001F."""
    return cajero


@pytest.fixture
def fraccionado_de_caja(datos_paquete):
    """
    Crea la caja de un fraccionado por unidades (precio de compra 1000,00, una
    caja en stock) y la fracciona: el fraccionado queda con el contenido.
    """

    def crear(codigo, contenido):
        caja = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre=f"Caja de cable {codigo}",
                cod_producto=codigo,
                cant_paquete=d(contenido),
                es_fraccionable=True,
                cod_fraccionable=f"{codigo}F",
                cant_stock=d("1"),
            )
        )
        return caja.fraccionar(1)[1]

    return crear


@pytest.fixture
def pin001(datos_paquete):
    """PIN001, sin precio de compra: precio de venta 0,00, stock 5."""
    datos = dict(datos_paquete, nombre='Pincel 2"', cod_producto="PIN001", cant_stock=d("5"))
    datos.pop("precio_compra")
    return ProductoEmpaquetado.crear(**datos)


@pytest.fixture
def latex_con_lotes(datos_paquete):
    """
    Crea LAT001 (expirable, precio de compra 100,00, precio de venta 224,00) con
    el stock indicado y "Liquidación látex" (30 %, 5 días de anticipación), con
    los lotes indicados como pares (cantidad, fecha de vencimiento), cargados en
    la fecha indicada.
    """

    def crear(cant_stock, lotes, cargados=HOY):
        producto = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Látex interior 4 L",
                cod_producto="LAT001",
                es_expirable=True,
                precio_compra=d("100.00"),
                cant_stock=d(cant_stock),
            )
        )
        descuento = DescPorExpiracion.crear("Liquidación látex", 30, 5, producto)
        descuento.producto.cargar_lotes([(d(c), f) for c, f in lotes], fecha=cargados)
        return producto

    return crear


@pytest.fixture
def latex_303(latex_con_lotes):
    """LAT001 con stock 16: el lote A de 6 vence el 30/10 y el B de 10 el 06/12."""
    return latex_con_lotes("16", [("6", date(2026, 10, 30)), ("10", date(2026, 12, 6))])


# fmt: off
ITEMS_605 = [
    ("TOR001", "Tornillo 6 mm", "Empaquetado", "Primavera", 2, d("224.00"), 20,
     d("448.00"), d("89.60"), d("358.40")),
    ("CEM001F", "Bolsa de cemento 25 kg - a granel", "Fraccionado", None, d("2.5"),
     d("89.60"), 0, d("224.00"), d("0.00"), d("224.00")),
]

ITEMS_607 = [
    ("LAT001", "Látex interior 4 L", "Empaquetado", "Liquidación látex", 6, d("224.00"), 30,
     d("1344.00"), d("403.20"), d("940.80")),
    ("LAT001", "Látex interior 4 L", "Empaquetado", None, 4, d("224.00"), 0,
     d("896.00"), d("0.00"), d("896.00")),
]
# fmt: on


# ############################################################################
# 8. ARMAR LA VENTA — CU-76 pasos 2 a 5 y 8, CO-84, D-331, D-335, D-336
# ############################################################################


class TestArmarLaVenta:
    def test_arma_los_items_y_los_importes(self, base, tor001, cem001f):
        """[CP-605]"""
        venta, items = Venta.armar([("TOR001", d("2")), ("CEM001F", d("2.5"))], fecha=HOY)

        assert resumen(items) == ITEMS_605
        assert [item.producto.pk for item in items] == [tor001.pk, cem001f.pk]
        assert (venta.subtotal, venta.descuento_total, venta.precio_total) == (
            d("672.00"),
            d("89.60"),
            d("582.40"),
        )

    def test_no_guarda_nada(self, base, tor001, cem001f):
        """[CP-605]"""
        Venta.armar([("TOR001", d("2")), ("CEM001F", d("2.5"))], fecha=HOY)

        assert not Venta.objects.exists()
        assert not ItemVenta.objects.exists()
        assert (stock(tor001), stock(cem001f)) == (40, 50)

    def test_un_producto_cargado_dos_veces_se_suma(self, base):
        """[CP-606]"""
        _, items = Venta.armar(
            [("TOR001", d("1")), ("CEM001F", d("1")), ("TOR001", d("2"))], fecha=HOY
        )

        assert [(i.cod_producto, i.cantidad, i.sub_total, i.precio_total) for i in items] == [
            ("TOR001", 3, d("672.00"), d("537.60")),
            ("CEM001F", 1, d("89.60"), d("89.60")),
        ]
        assert items[0].descuento_monto == d("134.40")

    def test_un_producto_con_distintos_descuentos_se_parte(self, base, latex_303):
        """[CP-607]"""
        venta, items = Venta.armar([("LAT001", d("10"))], fecha=HOY)

        assert resumen(items) == ITEMS_607
        assert (venta.subtotal, venta.descuento_total, venta.precio_total) == (
            d("2240.00"),
            d("403.20"),
            d("1836.80"),
        )

    def test_sin_productos_no_se_arma(self, base):
        """[CP-608]"""
        assert set(errores(cargas=[], fecha=HOY).message_dict) == {"productos"}

    def test_sin_productos_no_se_registra(self, base):
        """[CP-608]"""
        with pytest.raises(ValidationError) as error:
            Venta.registrar(base, [], "Efectivo", None, fecha_hora=A_LAS_1030)

        assert set(error.value.message_dict) == {"productos"}
        assert not Venta.objects.exists()

    def test_un_codigo_que_no_existe(self, base):
        """[CP-609]"""
        error = errores(cargas=[("XYZ999", d("1"))], fecha=HOY)

        assert set(error.message_dict) == {"XYZ999"}

    def test_un_producto_dado_de_baja(self, base, tor001):
        """[CP-609]"""
        Producto.objects.filter(pk=tor001.pk).update(baja=True)

        assert set(errores(cargas=[("TOR001", d("1"))], fecha=HOY).message_dict) == {"TOR001"}

    def test_un_producto_sin_precio_de_venta(self, base, pin001):
        """[CP-610]"""
        assert set(errores(cargas=[("PIN001", d("1"))], fecha=HOY).message_dict) == {"PIN001"}

    @pytest.mark.parametrize(
        "codigo, cantidad",
        [
            ("TOR001", "0"),
            ("TOR001", "-1"),
            ("TOR001", "1.5"),
            ("CEM001", "1.5"),
            ("CEM001F", "2.555"),
            ("CAB001F", "1.5"),
        ],
    )
    def test_cantidades_invalidas(self, base, fraccionado_de_caja, codigo, cantidad):
        """[CP-611]"""
        fraccionado_de_caja("CAB001", "100")

        error = errores(cargas=[(codigo, d(cantidad))], fecha=HOY)

        assert set(error.message_dict) == {codigo}

    @pytest.mark.parametrize(
        "codigo, cantidad",
        [("CEM001F", "2.55"), ("CEM001F", "0.01"), ("CEM001", "1"), ("TOR001", "1")],
    )
    def test_cantidades_validas(self, base, codigo, cantidad):
        """[CP-611]"""
        _, items = Venta.armar([(codigo, d(cantidad))], fecha=HOY)

        assert [(item.cod_producto, item.cantidad) for item in items] == [(codigo, d(cantidad))]

    @pytest.mark.parametrize(
        "codigo, cantidad, existentes", [("TOR001", "41", 40), ("CEM001F", "50.01", 50)]
    )
    def test_mas_que_el_stock(self, base, codigo, cantidad, existentes):
        """[CP-612]"""
        error = errores(cargas=[(codigo, d(cantidad))], fecha=HOY)

        assert set(error.message_dict) == {codigo}
        assert informa(error, codigo, existentes)

    @pytest.mark.parametrize("codigo, cantidad", [("TOR001", "40"), ("CEM001F", "50")])
    def test_todo_el_stock(self, base, codigo, cantidad):
        """[CP-612]"""
        _, items = Venta.armar([(codigo, d(cantidad))], fecha=HOY)

        assert sum(item.cantidad for item in items) == d(cantidad)

    def test_informa_todos_los_errores_a_la_vez(self, base, pin001):
        """[CP-613]"""
        error = errores(
            cargas=[("TOR001", d("0")), ("XYZ999", d("1")), ("PIN001", d("1"))], fecha=HOY
        )

        assert set(error.message_dict) == {"TOR001", "XYZ999", "PIN001"}

    def test_elimina_los_lotes_vencidos_antes_de_armar(self, base, latex_con_lotes):
        """[CP-614]"""
        # El lote de 3 venció el 26/10 y la tarea diaria todavía no lo eliminó.
        producto = latex_con_lotes(
            "9", [("3", date(2026, 10, 26)), ("6", date(2026, 10, 29))], cargados=date(2026, 10, 20)
        )

        error = errores(cargas=[("LAT001", d("9"))], fecha=HOY)

        assert set(error.message_dict) == {"LAT001"}
        assert informa(error, "LAT001", 6)
        descuento = DescPorExpiracion.objects.get(producto=producto)
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()
        ] == [(6, date(2026, 10, 29))]
        assert stock(producto) == 6

        _, items = Venta.armar([("LAT001", d("6"))], fecha=HOY)

        assert [(i.cantidad, i.descuento.nombre_desc, i.porcentaje_desc) for i in items] == [
            (6, "Liquidación látex", 30)
        ]

    def test_los_importes_se_redondean_hacia_arriba_en_el_medio(self, base, datos_paquete):
        """[CP-628]"""
        bolsa = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 30 kg",
                cod_producto="CEM002",
                tipo_medicion="Peso",
                cant_paquete=d("30"),
                es_fraccionable=True,
                cod_fraccionable="CEM002F",
                cant_stock=d("5"),
                umbral_minimo=1,
            )
        )
        _, fraccionado, _ = bolsa.fraccionar(1)
        DescPorPlazo.crear([fraccionado], "Granel", 25, 1, 10, 31, 10)

        _, items = Venta.armar([("CEM002F", d("0.5"))], fecha=HOY)

        assert [(i.precio_unit, i.sub_total, i.descuento_monto, i.precio_total) for i in items] == [
            (d("74.67"), d("37.34"), d("9.34"), d("28.00"))
        ]


# ############################################################################
# 9. REGISTRAR LA VENTA — CU-76 pasos 8 a 13, CO-85, CO-86, RF-12, D-332, D-334
# ############################################################################


class TestRegistrarLaVenta:
    def test_registra_la_venta(self, base, tor001, cem001f):
        """[CP-615]"""
        venta = armar_y_registrar(
            base,
            [("TOR001", d("2")), ("CEM001F", d("2.5"))],
            comentario="Paga con billete grande",
        )

        venta = Venta.objects.get(pk=venta.pk)
        assert (venta.cod_venta, venta.estado, venta.usuario, venta.cliente, venta.reserva) == (
            "VTA-00000001",
            "Exitosa",
            base,
            None,
            None,
        )
        assert (venta.fecha_hora, venta.metodo_de_pago, venta.comentario) == (
            A_LAS_1030,
            "Efectivo",
            "Paga con billete grande",
        )
        assert (venta.razon_anulacion, venta.notas_anulacion) == (None, None)
        assert (venta.subtotal, venta.descuento_total, venta.precio_total) == (
            d("672.00"),
            d("89.60"),
            d("582.40"),
        )
        assert (venta.ganancia, venta.perdida) == (d("282.40"), d("0.00"))
        assert resumen(venta.items.order_by("pk")) == ITEMS_605

    def test_descuenta_el_stock_de_cada_producto(self, base, tor001, cem001f):
        """[CP-615]"""
        armar_y_registrar(base, [("TOR001", d("2")), ("CEM001F", d("2.5"))])

        assert (stock(tor001), stock(cem001f)) == (38, d("47.5"))
        assert stock(cem001f.producto_origen) == 10

    def test_lo_registrado_no_cambia(self, base, tor001, primavera):
        """[CP-616]"""
        venta = armar_y_registrar(base, [("TOR001", d("2"))])
        tor001.modificar(
            nombre="Tornillo 6 mm zincado",
            marca=tor001.marca,
            modelo=tor001.modelo,
            categoria=tor001.categoria,
            tamano=tor001.tamano,
            precio_compra=d("200.00"),
            cant_reposicion=tor001.cant_reposicion,
        )
        primavera.modificar("Primavera", 50)

        venta = Venta.objects.get(pk=venta.pk)
        item = venta.items.get()
        assert (item.nombre_producto, item.precio_unit, item.porcentaje_desc) == (
            "Tornillo 6 mm",
            d("224.00"),
            20,
        )
        assert (item.descuento_monto, item.precio_total) == (d("89.60"), d("358.40"))
        assert (venta.precio_total, venta.ganancia) == (d("358.40"), d("158.40"))

    def test_codigos_correlativos(self, base):
        """[CP-615] paso 3"""
        primera = armar_y_registrar(base, [("TOR001", d("1"))])
        segunda = armar_y_registrar(base, [("TOR001", d("1"))])

        assert (primera.cod_venta, segunda.cod_venta) == ("VTA-00000001", "VTA-00000002")

    @pytest.mark.parametrize(
        "metodo, comentario, dato",
        [
            ("Tarjeta", None, "metodo_de_pago"),
            ("", None, "metodo_de_pago"),
            ("Efectivo", "x" * 201, "comentario"),
        ],
    )
    def test_metodo_y_comentario_invalidos(self, base, tor001, metodo, comentario, dato):
        """[CP-618]"""
        with pytest.raises(ValidationError) as error:
            armar_y_registrar(
                base, [("TOR001", d("1"))], metodo_de_pago=metodo, comentario=comentario
            )

        assert set(error.value.message_dict) == {dato}
        assert not Venta.objects.exists()
        assert stock(tor001) == 40

    def test_metodo_y_comentario_validos(self, base):
        """[CP-618]"""
        mercado_pago = armar_y_registrar(
            base, [("TOR001", d("1"))], metodo_de_pago="Mercado Pago", comentario=""
        )
        efectivo = armar_y_registrar(base, [("TOR001", d("1"))], comentario="x" * 200)

        mercado_pago.refresh_from_db()
        efectivo.refresh_from_db()
        assert (mercado_pago.metodo_de_pago, mercado_pago.comentario) == ("Mercado Pago", None)
        assert (efectivo.metodo_de_pago, efectivo.comentario) == ("Efectivo", "x" * 200)

    def test_un_total_menor_al_costo_es_perdida(self, base, tor001):
        """[CP-619]"""
        DescPorPlazo.crear([tor001], "Liquidación total", 60, 1, 10, 31, 10)

        venta = armar_y_registrar(base, [("TOR001", d("1"))])

        item = venta.items.get()
        assert (item.descuento.nombre_desc, item.descuento_monto, item.precio_total) == (
            "Liquidación total",
            d("134.40"),
            d("89.60"),
        )
        venta.refresh_from_db()
        assert (venta.ganancia, venta.perdida) == (d("0.00"), d("10.40"))

    def test_el_costo_se_redondea_al_final(self, base, fraccionado_de_caja):
        """[CP-620]"""
        fraccionado_de_caja("CAB001", "3")
        fraccionado_de_caja("CAB002", "3")

        venta = armar_y_registrar(base, [("CAB001F", d("1")), ("CAB002F", d("1"))])

        venta.refresh_from_db()
        assert (venta.precio_total, venta.ganancia, venta.perdida) == (
            d("1493.34"),
            d("826.67"),
            d("0.00"),
        )

    @freeze_time("2026-10-27 13:30:00")
    def test_descuenta_los_lotes_desde_el_que_vence_primero(self, base, latex_303):
        """[CP-621]"""
        venta = armar_y_registrar(base, [("LAT001", d("10"))])

        venta.refresh_from_db()
        assert resumen(venta.items.order_by("pk")) == ITEMS_607
        assert (venta.precio_total, venta.ganancia) == (d("1836.80"), d("836.80"))
        descuento = DescPorExpiracion.objects.get(producto=latex_303)
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()
        ] == [(6, date(2026, 12, 6))]
        assert stock(latex_303) == 6
        assert descuento.estado_desc == "Inactivo"

    def test_bajo_el_umbral_inicia_la_reposicion(
        self, base, tor001, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-622]"""
        from apps.proveedores.models import CatalogoPrecios, Consulta, Proveedor

        perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
        CatalogoPrecios.objects.create(proveedor=perez).items.create(
            cod_prod_prov="T-40",
            nombre_producto="Tornillos 6x40",
            cod_producto="TOR001",
            precio_compra=Decimal("900.00"),
        )
        with django_capture_on_commit_callbacks(execute=True):
            armar_y_registrar(base, [("TOR001", d("30"))])

        assert stock(tor001) == 10
        assert "Reposición automática" not in [a["operacion"] for a in anuncios]

        with django_capture_on_commit_callbacks(execute=True):
            armar_y_registrar(base, [("TOR001", d("1"))])

        assert stock(tor001) == 9
        # La consulta automática real, a Pérez, por la cantidad de reposición.
        consulta = Consulta.objects.get()
        assert consulta.es_automatica is True
        assert [
            (r.proveedor, r.items.get().producto.cod_producto) for r in consulta.respuestas.all()
        ] == [(perez, "TOR001")]

    @pytest.mark.parametrize(
        "cambio",
        [
            "precio_de_compra",
            "nombre",
            "formula",
            "desactivar_primavera",
            "nuevo_plazo_mayor",
            "otro_descuento_igual",
        ],
    )
    def test_si_algo_cambio_no_se_registra(self, base, tor001, primavera, cambio):
        """[CP-623]"""
        _, items = Venta.armar([("TOR001", d("2"))], fecha=HOY)
        if cambio == "precio_de_compra":
            tor001.modificar(
                nombre=tor001.nombre,
                marca=tor001.marca,
                modelo=tor001.modelo,
                categoria=tor001.categoria,
                tamano=tor001.tamano,
                precio_compra=d("110.00"),
                cant_reposicion=tor001.cant_reposicion,
            )
        elif cambio == "nombre":
            tor001.modificar(
                nombre="Tornillo 6 mm zincado",
                marca=tor001.marca,
                modelo=tor001.modelo,
                categoria=tor001.categoria,
                tamano=tor001.tamano,
                precio_compra=tor001.precio_compra,
                cant_reposicion=tor001.cant_reposicion,
            )
        elif cambio == "formula":
            FormulaCalculo.obtener_formula().modificar(21, 110)
        elif cambio == "desactivar_primavera":
            primavera.desactivar()
        elif cambio == "nuevo_plazo_mayor":
            DescPorPlazo.crear([tor001], "Black Friday", 25, 1, 10, 30, 11)
        else:
            DescPorPlazo.crear([tor001], "Octubre", 20, 1, 10, 31, 10)
            primavera.dar_baja()

        with pytest.raises(ValidationError) as error:
            Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert es_venta_cambiada(error.value)
        assert not Venta.objects.exists()
        assert stock(tor001) == 40

    def test_sin_stock_suficiente_no_se_registra(self, base, tor001):
        """[CP-623]"""
        _, items = Venta.armar([("TOR001", d("2"))], fecha=HOY)
        armar_y_registrar(base, [("TOR001", d("39"))])

        with pytest.raises(ValidationError) as error:
            Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert set(error.value.message_dict) == {"TOR001"}
        assert informa(error.value, "TOR001", 1)
        assert Venta.objects.count() == 1
        assert stock(tor001) == 1

    def test_un_producto_dado_de_baja_no_se_registra(self, base, tor001):
        """[CP-623]"""
        _, items = Venta.armar([("TOR001", d("2"))], fecha=HOY)
        Producto.objects.filter(pk=tor001.pk).update(baja=True)

        with pytest.raises(ValidationError) as error:
            Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert set(error.value.message_dict) == {"TOR001"}
        assert not Venta.objects.exists()
        assert stock(tor001) == 40

    @pytest.mark.parametrize("cambio", ["precio_unitario", "cantidad"])
    def test_se_compara_cada_item(self, base, tor001, cem001f, cambio):
        """[CP-623] pasos 9 y 10"""
        _, items = Venta.armar([("TOR001", d("2")), ("CEM001F", d("2.5"))], fecha=HOY)
        if cambio == "precio_unitario":
            items[0].precio_unit = d("230.00")
        else:
            items[1].cantidad = d("2.4")

        with pytest.raises(ValidationError) as error:
            Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert es_venta_cambiada(error.value)
        assert not Venta.objects.exists()
        assert not ItemVenta.objects.exists()
        assert (stock(tor001), stock(cem001f)) == (40, 50)

    def test_un_lote_que_vence_entre_el_armado_y_el_registro(self, base, latex_con_lotes):
        """[CP-625]"""
        producto = latex_con_lotes("8", [("2", date(2026, 10, 27)), ("6", date(2026, 12, 6))])
        _, items = Venta.armar([("LAT001", d("2"))], fecha=HOY)
        assert items[0].porcentaje_desc == 30

        with pytest.raises(ValidationError) as error:
            Venta.registrar(base, items, "Efectivo", None, fecha_hora=momento(28, 8))

        assert es_venta_cambiada(error.value)
        assert not Venta.objects.exists()
        descuento = DescPorExpiracion.objects.get(producto=producto)
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()
        ] == [
            (2, date(2026, 10, 27)),
            (6, date(2026, 12, 6)),
        ]
        assert stock(producto) == 8

        _, items = Venta.armar([("LAT001", d("2"))], fecha=date(2026, 10, 28))

        assert [(i.cantidad, i.descuento, i.porcentaje_desc) for i in items] == [(2, None, 0)]
        assert [lote.fecha_expiracion for lote in descuento.producto.lotes.all()] == [
            date(2026, 12, 6)
        ]
        assert stock(producto) == 6


# ############################################################################
# 10. REGISTROS SIMULTÁNEOS — CU-76, D-308, D-315, D-338
# ############################################################################


def en_otra_conexion(funcion):
    """
    Ejecuta la función en otro hilo, con su propia conexión a la base. Devuelve
    el hilo y un diccionario donde queda lo que devolvió ("resultado") o el
    error ("error").
    """
    salida = {}

    def correr():
        try:
            salida["resultado"] = funcion()
        except Exception as error:  # noqa: BLE001
            salida["error"] = error
        finally:
            connection.close()

    hilo = threading.Thread(target=correr)
    hilo.start()
    return hilo, salida


@pytest.mark.django_db(transaction=True)
class TestRegistrosSimultaneos:
    def test_dos_ventas_toman_codigos_distintos(self, base):
        """[CP-626]"""
        _, items_tornillo = Venta.armar([("TOR001", d("1"))], fecha=HOY)
        _, items_cemento = Venta.armar([("CEM001F", d("1"))], fecha=HOY)

        with transaction.atomic():
            primera = Venta.registrar(base, items_tornillo, "Efectivo", None, fecha_hora=A_LAS_1030)
            hilo, segunda = en_otra_conexion(
                lambda: Venta.registrar(
                    base, items_cemento, "Efectivo", None, fecha_hora=A_LAS_1030
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in segunda
        assert (primera.cod_venta, segunda["resultado"].cod_venta) == (
            "VTA-00000001",
            "VTA-00000002",
        )

    def test_dos_ventas_de_la_ultima_unidad(self, cajero, datos_paquete):
        """[CP-627]"""
        tornillo = ProductoEmpaquetado.crear(
            **dict(datos_paquete, precio_compra=d("100.00"), cant_stock=d("1"))
        )
        DescPorPlazo.crear([tornillo], "Primavera", 20, 21, 9, 20, 12)
        _, items_primera = Venta.armar([("TOR001", d("1"))], fecha=HOY)
        _, items_segunda = Venta.armar([("TOR001", d("1"))], fecha=HOY)

        with transaction.atomic():
            Venta.registrar(cajero, items_primera, "Efectivo", None, fecha_hora=A_LAS_1030)
            hilo, segunda = en_otra_conexion(
                lambda: Venta.registrar(
                    cajero, items_segunda, "Efectivo", None, fecha_hora=A_LAS_1030
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert set(segunda["error"].message_dict) == {"TOR001"}
        assert informa(segunda["error"], "TOR001", 0)
        assert Venta.objects.count() == 1
        assert stock(tornillo) == 0


# ############################################################################
# 11. HISTORIAL DE DESCUENTOS AL REGISTRAR LA VENTA — CU-100, D-298, D-343
# ############################################################################


def entradas(venta=None):
    """
    Las entradas del historial (de la venta, si se indica) como tuplas: descuento,
    venta, nombre del descuento, fecha y hora, tipo, nombre y código del
    producto, porcentaje y cantidad vendida.
    """
    historial = HistorialDescuento.objects.order_by("pk")
    if venta is not None:
        historial = historial.filter(venta=venta)
    return [
        (
            entrada.descuento_id,
            entrada.venta_id,
            entrada.nombre_descuento,
            entrada.fecha_hora_registro,
            entrada.tipo_descuento,
            entrada.nombre_producto,
            entrada.cod_producto,
            entrada.porcentaje_desc,
            entrada.cant_vendida,
        )
        for entrada in historial
    ]


class TestHistorialDeDescuentos:
    def test_un_producto_partido_registra_dos_entradas(self, base, latex_303):
        """[CP-638]"""
        octubre = DescPorPlazo.crear([latex_303], "Octubre", 15, 1, 10, 31, 10)
        liquidacion = DescPorExpiracion.objects.get(producto=latex_303)

        venta = armar_y_registrar(base, [("LAT001", d("10"))])

        latex = ("Látex interior 4 L", "LAT001")
        # fmt: off
        assert entradas() == [
            (liquidacion.pk, venta.pk, "Liquidación látex", A_LAS_1030, "Expiración", *latex,
             30, d("6")),
            (octubre.pk, venta.pk, "Octubre", A_LAS_1030, "Plazo", *latex, 15, d("4")),
        ]
        # fmt: on

    def test_solo_los_items_con_descuento_registran_entradas(self, base, latex_303):
        """[CP-639]"""
        sin_descuento = armar_y_registrar(base, [("CEM001F", d("2.5"))])
        con_uno = armar_y_registrar(base, [("TOR001", d("2")), ("CEM001F", d("2.5"))])
        latex = armar_y_registrar(base, [("LAT001", d("10"))])

        assert entradas(sin_descuento) == []
        assert [(e[2], e[6], e[8]) for e in entradas(con_uno)] == [("Primavera", "TOR001", 2)]
        assert [(e[2], e[6], e[8]) for e in entradas(latex)] == [("Liquidación látex", "LAT001", 6)]

    def test_una_entrada_por_item_con_la_misma_venta_y_fecha(self, base, primavera, cem001f):
        """[CP-640]"""
        granel = DescPorPlazo.crear([cem001f], "Granel", 25, 1, 10, 30, 11)

        venta = armar_y_registrar(base, [("TOR001", d("3")), ("CEM001F", d("0.5"))])

        # fmt: off
        assert entradas() == [
            (primavera.pk, venta.pk, "Primavera", A_LAS_1030, "Plazo", "Tornillo 6 mm",
             "TOR001", 20, d("3")),
            (granel.pk, venta.pk, "Granel", A_LAS_1030, "Plazo",
             "Bolsa de cemento 25 kg - a granel", "CEM001F", 25, d("0.50")),
        ]
        # fmt: on

    def test_la_entrada_conserva_los_datos(self, base, tor001, primavera):
        """[CP-616] paso 4"""
        armar_y_registrar(base, [("TOR001", d("2"))])
        primavera.modificar("Primavera 2026", 50)
        tor001.modificar(
            nombre="Tornillo 6 mm zincado",
            marca=tor001.marca,
            modelo=tor001.modelo,
            categoria=tor001.categoria,
            tamano=tor001.tamano,
            precio_compra=tor001.precio_compra,
            cant_reposicion=tor001.cant_reposicion,
        )

        [entrada] = entradas()
        assert (entrada[2], entrada[5], entrada[7]) == ("Primavera", "Tornillo 6 mm", 20)

    def test_si_falla_el_historial_no_se_registra_la_venta(self, base, tor001, latex_303):
        """[CP-642]"""
        _, items = Venta.armar([("TOR001", d("2")), ("LAT001", d("10"))], fecha=HOY)

        with patch.object(
            HistorialDescuento,
            "registrar_entrada_desc",
            side_effect=RuntimeError("Falla del historial"),
        ):
            with pytest.raises(RuntimeError):
                Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert not Venta.objects.exists()
        assert not ItemVenta.objects.exists()
        assert entradas() == []
        assert (stock(tor001), stock(latex_303)) == (40, 16)
        descuento = DescPorExpiracion.objects.get(producto=latex_303)
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()
        ] == [
            (6, date(2026, 10, 30)),
            (10, date(2026, 12, 6)),
        ]

    def test_una_venta_cambiada_no_deja_entradas(self, base, primavera):
        """[CP-623] paso 4: el historial"""
        _, items = Venta.armar([("TOR001", d("2"))], fecha=HOY)
        primavera.desactivar()

        with pytest.raises(ValidationError) as error:
            Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert es_venta_cambiada(error.value)
        assert entradas() == []

    def test_una_venta_sin_stock_no_deja_entradas(self, base):
        """[CP-623] paso 7: el historial"""
        _, items = Venta.armar([("TOR001", d("2"))], fecha=HOY)
        otra = armar_y_registrar(base, [("TOR001", d("39"))])

        with pytest.raises(ValidationError):
            Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert [(e[1], e[8]) for e in entradas()] == [(otra.pk, 39)]

    def test_un_descuento_renombrado_se_registra_con_su_nombre_nuevo(self, base, primavera):
        """[CP-644]"""
        _, items = Venta.armar([("TOR001", d("2"))], fecha=HOY)
        primavera.modificar("Primavera 2026", 20)

        venta = Venta.registrar(base, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        assert [(e[1], e[2], e[7]) for e in entradas()] == [(venta.pk, "Primavera 2026", 20)]


# ############################################################################
# 12. ANULAR LA VENTA — CU-77, CO-87, CO-88, RF-13, D-304 a D-307, D-346, D-347,
#     D-398
# ############################################################################

MANANA = date(2026, 10, 28)
VENCIDO = "El plazo de anulación se encuentra vencido."
YA_ANULADA = "La venta ya está anulada."


def importes(venta):
    """
    Estado, razón, notas, ganancia, pérdida, pérdida por anulación y fecha de
    anulación de la venta, leídos de la base.
    """
    venta = Venta.objects.get(pk=venta.pk)
    return (
        venta.estado,
        venta.razon_anulacion,
        venta.notas_anulacion,
        venta.ganancia,
        venta.perdida,
        venta.perdida_anulacion,
        venta.fecha_hora_anulacion,
    )


def rechazo(venta, *argumentos, **opciones):
    """Intenta anular la venta, que debe rechazarse, y devuelve el error."""
    with pytest.raises(ValidationError) as error:
        venta.anular(*argumentos, **opciones)
    return error.value


class TestAnularLaVenta:
    @pytest.fixture
    def vender(self, base):
        """Registra una venta de 2 TOR001 con "Primavera": total 358,40, ganancia 158,40."""
        return lambda **opciones: armar_y_registrar(base, [("TOR001", d("2"))], **opciones)

    def test_anular_por_devolucion(self, vender):
        """[CP-645]"""
        venta = vender()

        # La fecha de anulación es la del momento en que se anula (D-1052).
        with freeze_time(momento(28, 10, 15)):
            anulada = venta.anular("Devolución", "El cliente devolvió la mercadería", fecha=MANANA)

        assert anulada.pk == venta.pk
        # La ganancia y la pérdida quedan como estaban (D-1053).
        assert importes(venta) == (
            "Anulada",
            "Devolución",
            "El cliente devolvió la mercadería",
            d("158.40"),
            d("0.00"),
            d("0.00"),
            momento(28, 10, 15),
        )
        guardada = Venta.objects.get(pk=venta.pk)
        assert (guardada.cod_venta, guardada.fecha_hora, guardada.metodo_de_pago) == (
            "VTA-00000001",
            A_LAS_1030,
            "Efectivo",
        )
        assert (guardada.subtotal, guardada.descuento_total, guardada.precio_total) == (
            d("448.00"),
            d("89.60"),
            d("358.40"),
        )

    @pytest.mark.parametrize("razon", ["Mercadería defectuosa", "Otro"])
    def test_anular_con_perdida(self, vender, razon):
        """[CP-646]"""
        venta = vender()

        with freeze_time(momento(28, 10, 15)):
            venta.anular(razon, None, fecha=MANANA)

        assert importes(venta) == (
            "Anulada",
            razon,
            None,
            d("158.40"),
            d("0.00"),
            d("200.00"),
            momento(28, 10, 15),
        )

    @pytest.mark.parametrize("razon, perdida", [("Otro", d("100.00")), ("Devolución", d("0.00"))])
    def test_anular_una_venta_con_perdida(self, base, tor001, razon, perdida):
        """[CP-647]"""
        DescPorPlazo.crear([tor001], "Liquidación total", 60, 1, 10, 31, 10)
        venta = armar_y_registrar(base, [("TOR001", d("1"))])
        assert importes(venta)[3:6] == (d("0.00"), d("10.40"), d("0.00"))

        venta.anular(razon, None, fecha=MANANA)

        assert importes(venta)[3:6] == (d("0.00"), d("10.40"), perdida)

    @pytest.mark.parametrize("dia", [HOY, date(2026, 12, 1)])
    def test_dentro_del_plazo(self, vender, dia):
        """[CP-648] pasos 1 y 2"""
        venta = vender()

        venta.anular("Devolución", None, fecha=dia)

        assert importes(venta)[0] == "Anulada"

    def test_fuera_del_plazo(self, vender):
        """[CP-648] paso 3"""
        venta = vender()

        error = rechazo(venta, "Devolución", None, fecha=date(2026, 12, 2))

        assert error.messages == [VENCIDO]
        assert importes(venta) == ("Exitosa", None, None, d("158.40"), d("0.00"), d("0.00"), None)

    def test_el_plazo_se_cuenta_desde_la_fecha_local(self, vender):
        """[CP-648] paso 4"""
        a_las_2330 = momento(27, 23, 30)
        primera = vender(fecha_hora=a_las_2330)
        segunda = vender(fecha_hora=a_las_2330)

        primera.anular("Devolución", None, fecha=date(2026, 12, 1))
        error = rechazo(segunda, "Devolución", None, fecha=date(2026, 12, 2))

        assert importes(primera)[0] == "Anulada"
        assert error.messages == [VENCIDO]
        assert importes(segunda)[0] == "Exitosa"

    def test_una_venta_anulada_no_se_anula_de_nuevo(self, vender):
        """[CP-649]"""
        venta = vender()
        venta.anular("Devolución", "Primera", fecha=MANANA)

        error = rechazo(venta, "Otro", "Segunda", fecha=MANANA)

        assert error.messages == [YA_ANULADA]
        assert importes(venta)[:6] == (
            "Anulada",
            "Devolución",
            "Primera",
            d("158.40"),
            d("0.00"),
            d("0.00"),
        )

    @pytest.mark.parametrize("razon", [None, "", "Reembolso"])
    def test_razon_invalida(self, vender, razon):
        """[CP-650] pasos 1 y 3"""
        venta = vender()

        error = rechazo(venta, razon, None, fecha=MANANA)

        assert set(error.message_dict) == {"razon_anulacion"}
        assert importes(venta) == ("Exitosa", None, None, d("158.40"), d("0.00"), d("0.00"), None)

    def test_notas_demasiado_largas(self, vender):
        """[CP-650] pasos 2 y 3"""
        venta = vender()

        error = rechazo(venta, "Otro", "x" * 201, fecha=MANANA)

        assert set(error.message_dict) == {"notas_anulacion"}
        assert importes(venta) == ("Exitosa", None, None, d("158.40"), d("0.00"), d("0.00"), None)

    @pytest.mark.parametrize("notas, guardadas", [("", None), ("x" * 200, "x" * 200)])
    def test_notas_vacias_y_limite(self, vender, notas, guardadas):
        """[CP-650] paso 4"""
        venta = vender()

        venta.anular("Otro", notas, fecha=MANANA)

        assert importes(venta)[:3] == ("Anulada", "Otro", guardadas)

    def test_anular_no_cambia_el_resto(self, base, tor001, latex_303):
        """[CP-651]"""
        venta = armar_y_registrar(base, [("TOR001", d("2")), ("LAT001", d("10"))])
        items = resumen(venta.items.order_by("pk"))
        historial = entradas(venta)
        descuento = DescPorExpiracion.objects.get(producto=latex_303)

        venta.anular("Devolución", None, fecha=MANANA)

        assert (stock(tor001), stock(latex_303)) == (38, 6)
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()
        ] == [(6, date(2026, 12, 6))]
        assert resumen(venta.items.order_by("pk")) == items
        assert entradas(venta) == historial
        assert [(e[2], e[8]) for e in historial] == [("Primavera", 2), ("Liquidación látex", 6)]

    @pytest.mark.django_db(transaction=True)
    def test_dos_anulaciones_simultaneas(self, vender):
        """[CP-652]"""
        venta = vender()
        otra = Venta.objects.get(pk=venta.pk)

        with transaction.atomic():
            venta.anular("Devolución", None, fecha=MANANA)
            hilo, segunda = en_otra_conexion(lambda: otra.anular("Otro", None, fecha=MANANA))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].messages == [YA_ANULADA]
        assert importes(venta)[:6] == (
            "Anulada",
            "Devolución",
            None,
            d("158.40"),
            d("0.00"),
            d("0.00"),
        )

    @pytest.mark.parametrize(
        "rechazada",
        ["razon", "notas", "plazo", "ya_anulada", "leida_antes"],
    )
    def test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos(self, vender, rechazada):
        """[CP-654]"""
        venta = vender()
        argumentos = {
            "razon": ("Reembolso", None, MANANA),
            "notas": ("Otro", "x" * 201, MANANA),
            "plazo": ("Otro", None, date(2026, 12, 2)),
            "ya_anulada": ("Otro", "Segunda", MANANA),
            "leida_antes": ("Otro", None, MANANA),
        }[rechazada]
        if rechazada == "ya_anulada":
            venta.anular("Devolución", "Primera", fecha=MANANA)
        elif rechazada == "leida_antes":
            Venta.objects.get(pk=venta.pk).anular("Devolución", None, fecha=MANANA)

        error = rechazo(venta, *argumentos[:2], fecha=argumentos[2])

        if rechazada == "leida_antes":
            assert error.messages == [YA_ANULADA]
        en_memoria = (
            venta.estado,
            venta.razon_anulacion,
            venta.notas_anulacion,
            venta.ganancia,
            venta.perdida,
            venta.perdida_anulacion,
            venta.fecha_hora_anulacion,
        )
        assert en_memoria == importes(venta)
        if rechazada in ("razon", "notas", "plazo"):
            assert en_memoria == ("Exitosa", None, None, d("158.40"), d("0.00"), d("0.00"), None)

    def test_si_el_plazo_sigue_vigente(self, vender):
        """[CP-775] pasos 1 y 4"""
        venta = vender()
        dias = (HOY, date(2026, 12, 1), date(2026, 12, 2))

        respuestas = [venta.plazo_anulacion_vigente(dia) for dia in dias]

        assert respuestas == [True, True, False]
        assert all(isinstance(respuesta, bool) for respuesta in respuestas)
        assert importes(venta) == ("Exitosa", None, None, d("158.40"), d("0.00"), d("0.00"), None)

        venta.anular("Devolución", None, fecha=HOY)

        assert [venta.plazo_anulacion_vigente(dia) for dia in (HOY, date(2026, 12, 2))] == [
            True,
            False,
        ]
        assert importes(venta)[:6] == (
            "Anulada",
            "Devolución",
            None,
            d("158.40"),
            d("0.00"),
            d("0.00"),
        )

    @freeze_time("2026-10-27 13:30:00")  # 10:30 en la hora local
    def test_sin_indicar_el_dia_es_hoy(self, vender):
        """[CP-775] paso 2"""
        assert vender().plazo_anulacion_vigente() is True

    def test_el_plazo_vigente_se_cuenta_desde_la_fecha_local(self, vender):
        """[CP-775] paso 3"""
        venta = vender(fecha_hora=momento(27, 23, 30))

        assert venta.plazo_anulacion_vigente(date(2026, 12, 1)) is True
        assert venta.plazo_anulacion_vigente(date(2026, 12, 2)) is False


# ############################################################################
# 14. CLAVE DE COBRO — CU-76 pasos 10 y 11, D-332, D-359
# ############################################################################

CLAVE = uuid.UUID("6f1c0e0a-0000-4000-8000-000000000001")


class TestClaveDeCobro:
    def test_la_venta_guarda_su_clave(self, base):
        """[CP-685]"""
        con_clave = armar_y_registrar(base, [("TOR001", d("2"))], clave_cobro=CLAVE)
        sin_clave = [armar_y_registrar(base, [("TOR001", d("1"))]) for _ in range(2)]

        claves = [Venta.objects.get(pk=v.pk).clave_cobro for v in [con_clave, *sin_clave]]
        assert claves[0] == CLAVE
        assert all(isinstance(clave, uuid.UUID) for clave in claves)
        assert len(set(claves)) == 3

    def test_la_misma_clave_no_registra_dos_ventas(self, base, tor001, latex_303):
        """[CP-686]"""
        _, items = Venta.armar([("TOR001", d("2")), ("LAT001", d("10"))], fecha=HOY)
        primera = Venta.registrar(
            base, items, "Efectivo", None, fecha_hora=A_LAS_1030, clave_cobro=CLAVE
        )

        segunda = Venta.registrar(
            base, items, "Efectivo", None, fecha_hora=A_LAS_1030, clave_cobro=CLAVE
        )

        assert segunda.pk == primera.pk
        assert segunda.cod_venta == "VTA-00000001"
        assert Venta.objects.count() == 1
        assert ItemVenta.objects.count() == 3
        assert HistorialDescuento.objects.count() == 2
        assert (stock(tor001), stock(latex_303)) == (38, 6)
        descuento = DescPorExpiracion.objects.get(producto=latex_303)
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()
        ] == [(6, date(2026, 12, 6))]

    def test_la_clave_es_obligatoria_y_unica(self, cajero):
        """[CP-687]"""
        Venta.objects.create(**datos_venta(cajero, clave_cobro=CLAVE))

        repetida = Venta(**datos_venta(cajero, cod_venta="VTA-00000002", clave_cobro=CLAVE))
        with pytest.raises(ValidationError) as error:
            repetida.full_clean()
        assert "clave_cobro" in error.value.message_dict

        for clave in (CLAVE, None):
            with pytest.raises(IntegrityError), transaction.atomic():
                Venta.objects.create(
                    **datos_venta(cajero, cod_venta="VTA-00000003", clave_cobro=clave)
                )

    @pytest.mark.django_db(transaction=True)
    def test_dos_registros_simultaneos_con_la_misma_clave(self, base, tor001):
        """[CP-688]"""
        _, items = Venta.armar([("TOR001", d("2"))], fecha=HOY)
        _, mismos = Venta.armar([("TOR001", d("2"))], fecha=HOY)

        with transaction.atomic():
            primera = Venta.registrar(
                base, items, "Efectivo", None, fecha_hora=A_LAS_1030, clave_cobro=CLAVE
            )
            hilo, segunda = en_otra_conexion(
                lambda: Venta.registrar(
                    base, mismos, "Efectivo", None, fecha_hora=A_LAS_1030, clave_cobro=CLAVE
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in segunda
        assert segunda["resultado"].pk == primera.pk
        assert Venta.objects.count() == 1
        assert stock(tor001) == 38
