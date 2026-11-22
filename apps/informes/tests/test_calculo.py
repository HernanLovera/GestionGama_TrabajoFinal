"""
Pruebas del cálculo de los datos del informe de ventas (paso 2 de informes) —
Gestión Gama.

Pruebas de integración de datos_del_informe con los modelos de ventas,
descuentos e inventario: qué cuenta en cada mes, los importes, el período
anterior y las variaciones, los productos vendidos, el ranking, la facturación
por categoría, el período sin operaciones y lo que se vincula al informe.

Fuentes: CU-54, CU-55, RF-16 y las decisiones del autor D-1059 a D-1069
(docs/Informes/pruebas/PRUEBAS_informes_calculo.md), con D-1052 a D-1054 de
ventas.

Las ventas, sus renglones, el historial de descuentos y las reservas se guardan
directamente en la base, con sus datos ya válidos y con fechas fijas en hora de
Argentina (D-1068): el cálculo solo los lee. El historial se registra con la
operación de ventas que lo hace al registrar una venta.
"""

from datetime import date, datetime
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.informes.models import InformeVenta
from apps.informes.servicios import datos_del_informe
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.ventas.models import HistorialDescuento, ItemVenta, Reserva, Venta
from apps.ventas.tests.conftest import datos_reserva, datos_venta

OCTUBRE = (date(2026, 10, 1), date(2026, 10, 31))
SEPTIEMBRE = (date(2026, 9, 1), date(2026, 9, 30))
NOVIEMBRE = (date(2026, 11, 1), date(2026, 11, 30))

CANTIDADES = (
    "ventas_exitosas",
    "ventas_anuladas",
    "ventas_registradas",
    "reservas_exitosas",
    "reservas_anuladas",
    "reservas_registradas",
)
IMPORTES = (
    "facturacion",
    "ganancias",
    "perdidas_bajo_costo",
    "perdidas_anulaciones",
    "resultado_neto",
    "margen_bruto",
)


def en(dia, mes, hora=10, minuto=0, anio=2026):
    """Fecha y hora en la zona horaria del sistema (Argentina)."""
    return timezone.make_aware(datetime(anio, mes, dia, hora, minuto))


def pesos(texto):
    return Decimal(texto)


def valores(datos, claves):
    return tuple(datos[clave] for clave in claves)


def numeros(*valores_esperados):
    """Los importes esperados como Decimal; None queda None (sin margen)."""
    return tuple(None if v is None else Decimal(v) for v in valores_esperados)


@pytest.fixture
def vender(cajero):
    """
    Guarda directamente en la base una venta de cajero1 sin descuentos, con su
    total, su ganancia o su pérdida. Anulada, con su fecha de anulación, su
    razón y la pérdida por anulación que calcula anular (0 con "Devolución";
    si no, total − ganancia + pérdida).
    """

    def guardar(
        numero,
        cuando,
        total="1000.00",
        ganancia="0.00",
        perdida="0.00",
        anulada=None,
        razon="Mercadería defectuosa",
        **cambios,
    ):
        total, ganancia, perdida = Decimal(total), Decimal(ganancia), Decimal(perdida)
        datos = datos_venta(
            cajero,
            cod_venta=f"VTA-{numero:08d}",
            fecha_hora=cuando,
            subtotal=total,
            descuento_total=Decimal("0.00"),
            precio_total=total,
            ganancia=ganancia,
            perdida=perdida,
        )
        if anulada is not None:
            datos.update(
                estado="Anulada",
                razon_anulacion=razon,
                fecha_hora_anulacion=anulada,
                perdida_anulacion=(
                    Decimal("0.00") if razon == "Devolución" else total - ganancia + perdida
                ),
            )
        datos.update(cambios)
        return Venta.objects.create(**datos)

    return guardar


@pytest.fixture
def reservar(cliente):
    """Guarda directamente en la base una reserva de Juan Pérez."""

    def guardar(numero, reservado, estado="Pendiente", finalizada=None):
        return Reserva.objects.create(
            **datos_reserva(
                cliente,
                cod_reserva=f"RVA-{numero:08d}",
                fecha_hora_reservado=reservado,
                estado=estado,
                fecha_hora_finalizacion=finalizada,
            )
        )

    return guardar


@pytest.fixture
def alta(db):
    """Da de alta un producto empaquetado con su categoría (y su fraccionado, si se indica)."""
    FormulaCalculo.obtener_formula()
    marca = Marca.objects.create(nombre="Stanley")
    modelo = Modelo.objects.create(nombre="Estándar")
    tamano = Tamano.objects.create(nombre="Único")

    def crear(nombre, codigo, categoria, tipo_medicion="Unidades", fraccionado=None, **cambios):
        datos = {
            "nombre": nombre,
            "cod_producto": codigo,
            "marca": marca,
            "modelo": modelo,
            "categoria": categoria,
            "tamano": tamano,
            "tipo_medicion": tipo_medicion,
            "precio_compra": Decimal("1000.00"),
            "es_fraccionable": fraccionado is not None,
            "cod_fraccionable": fraccionado,
            "es_expirable": False,
            "cant_paquete": Decimal("100") if tipo_medicion == "Unidades" else Decimal("1"),
            "cant_reposicion": 20,
            "cant_stock": Decimal("500"),
            "umbral_minimo": 10,
        }
        datos.update(cambios)
        return ProductoEmpaquetado.crear(**datos)

    return crear


def categoria(nombre, padre=None):
    return Categoria.objects.create(nombre=nombre, padre=padre)


def renglon(venta, producto, cantidad, precio, descuento=None, porcentaje=0, nombre=None):
    """Guarda un renglón de la venta, con sus importes."""
    cantidad, precio = Decimal(cantidad), Decimal(precio)
    subtotal = (precio * cantidad).quantize(Decimal("0.01"))
    monto = (subtotal * porcentaje / 100).quantize(Decimal("0.01"))
    return ItemVenta.objects.create(
        venta=venta,
        producto=producto,
        descuento=descuento,
        cantidad=cantidad,
        precio_unit=precio,
        porcentaje_desc=porcentaje,
        sub_total=subtotal,
        descuento_monto=monto,
        precio_total=subtotal - monto,
        nombre_producto=nombre or producto.nombre,
        cod_producto=producto.cod_producto,
        tipo_producto=producto.tipo_producto,
    )


def con_renglones(vender, numero, cuando, renglones, **cambios):
    """
    Guarda una venta con sus renglones (producto, cantidad, precio y, si
    tiene, descuento y porcentaje), con los importes de la venta sumados de los
    renglones, y registra su historial de descuentos.
    """
    venta = vender(numero, cuando, **cambios)
    items = [renglon(venta, *datos) for datos in renglones]
    venta.subtotal = sum(item.sub_total for item in items)
    venta.descuento_total = sum(item.descuento_monto for item in items)
    venta.precio_total = sum(item.precio_total for item in items)
    if venta.estado == "Anulada" and venta.razon_anulacion != "Devolución":
        venta.perdida_anulacion = venta.precio_total
    venta.save()
    HistorialDescuento.registrar_entrada_desc(venta, items)
    return venta


def fila(producto):
    return (
        producto["codigo"],
        producto["nombre"],
        producto["categoria"],
        producto["cantidad"],
        producto["facturado"],
    )


def nombres(productos):
    return [producto["nombre"] for producto in productos]


# ############################################################################
# 1. QUÉ CUENTA EN CADA MES — D-1059
# ############################################################################


@pytest.mark.django_db
class TestQueCuentaEnCadaMes:
    def test_las_ventas_de_cada_mes(self, vender):
        """[CP-1972]"""
        vender(1, en(1, 10, 0, 0))
        vender(2, en(31, 10, 23, 59))
        vender(3, en(30, 9, 23, 59))
        vender(4, en(1, 11, 0, 0))
        vender(5, en(10, 10, 10), anulada=en(10, 10, 12))
        vender(6, en(20, 9, 10), anulada=en(5, 10, 9))
        vender(7, en(25, 10, 10), anulada=en(3, 11, 9))

        ventas = ("ventas_exitosas", "ventas_anuladas", "ventas_registradas")
        for periodo, esperado in (
            (OCTUBRE, (3, 2, 5)),
            (SEPTIEMBRE, (2, 0, 2)),
            (NOVIEMBRE, (1, 1, 2)),
        ):
            datos = datos_del_informe(*periodo)
            [mes] = datos["meses"]
            assert valores(mes, ventas) == esperado
            assert valores(datos["total"], ventas) == esperado

    def test_las_reservas_de_cada_mes(self, reservar):
        """[CP-1973]"""
        reservar(1, en(30, 9, 18), "Confirmada", en(1, 10, 9))
        reservar(2, en(10, 10, 10), "Anulada", en(11, 10, 10))
        reservar(3, en(30, 10, 10), "Confirmada", en(2, 11, 10))
        reservar(4, en(31, 10, 12))
        reservar(5, en(5, 10, 9), "Confirmada", en(5, 10, 11))

        reservas = ("reservas_exitosas", "reservas_anuladas", "reservas_registradas")
        assert valores(datos_del_informe(*OCTUBRE)["total"], reservas) == (2, 1, 3)
        assert valores(datos_del_informe(*SEPTIEMBRE)["total"], reservas) == (0, 0, 0)
        assert valores(datos_del_informe(*NOVIEMBRE)["total"], reservas) == (1, 0, 1)


# ############################################################################
# 2. LOS IMPORTES — D-1060
# ############################################################################


@pytest.mark.django_db
class TestLosImportes:
    def test_los_importes_de_un_mes(self, vender):
        """[CP-1974]"""
        vender(1, en(5, 10), "10000.00", ganancia="2500.00")
        vender(2, en(12, 10), "4000.00", perdida="300.00")
        vender(3, en(20, 10), "6000.00", ganancia="1500.00")
        vender(4, en(8, 10), "3584.00", ganancia="1184.00", anulada=en(9, 10))
        vender(5, en(15, 9), "3584.00", ganancia="1184.00", anulada=en(10, 10))
        vender(6, en(22, 9), "5000.00", ganancia="1000.00", anulada=en(12, 10), razon="Devolución")
        vender(7, en(25, 9), "2000.00", perdida="400.00", anulada=en(14, 10), razon="Devolución")
        vender(8, en(28, 9), "2000.00", perdida="400.00", anulada=en(5, 11), razon="Devolución")
        assert Venta.objects.get(cod_venta="VTA-00000004").perdida_anulacion == pesos("2400.00")

        octubre = datos_del_informe(*OCTUBRE)["total"]
        assert valores(octubre, IMPORTES) == numeros(
            "20000.00", "4000.00", "300.00", "6584.00", "-2884.00", "18.5"
        )

        noviembre = datos_del_informe(*NOVIEMBRE)["total"]
        assert (noviembre["ventas_exitosas"], noviembre["ventas_anuladas"]) == (0, 1)
        assert valores(noviembre, IMPORTES) == numeros(
            "0.00", "0.00", "0.00", "-400.00", "400.00", None
        )

    def test_un_periodo_de_varios_meses(self, vender):
        """[CP-1975]"""
        vender(1, en(10, 8), "1000.00", ganancia="300.00")
        vender(2, en(20, 8), "3000.00", ganancia="1000.00", anulada=en(15, 10))
        vender(3, en(5, 10), "2000.00", ganancia="500.00")
        vender(4, en(6, 10), "1000.00", perdida="100.00")

        datos = datos_del_informe(date(2026, 8, 1), date(2026, 10, 31))
        agosto, septiembre, octubre = datos["meses"]
        total = datos["total"]

        assert (agosto["desde"], agosto["hasta"]) == (date(2026, 8, 1), date(2026, 8, 31))
        assert (septiembre["desde"], septiembre["hasta"]) == (date(2026, 9, 1), date(2026, 9, 30))
        assert (octubre["desde"], octubre["hasta"]) == (date(2026, 10, 1), date(2026, 10, 31))
        assert (total["desde"], total["hasta"]) == (date(2026, 8, 1), date(2026, 10, 31))

        assert valores(agosto, CANTIDADES[:3]) == (2, 0, 2)
        assert valores(agosto, IMPORTES) == numeros(
            "4000.00", "1300.00", "0.00", "0.00", "1300.00", "32.5"
        )
        assert valores(septiembre, CANTIDADES) == (0, 0, 0, 0, 0, 0)
        assert valores(septiembre, IMPORTES) == numeros("0", "0", "0", "0", "0", None)
        assert valores(octubre, CANTIDADES[:3]) == (2, 1, 3)
        assert valores(octubre, IMPORTES) == numeros(
            "3000.00", "500.00", "100.00", "3000.00", "-2600.00", "13.3"
        )
        assert valores(total, CANTIDADES[:3]) == (4, 1, 5)
        assert valores(total, IMPORTES) == numeros(
            "7000.00", "1800.00", "100.00", "3000.00", "-1300.00", "24.3"
        )
        assert datos["sin_operaciones"] is False


# ############################################################################
# 3. EL PERÍODO ANTERIOR Y LAS VARIACIONES — D-1061
# ############################################################################


@pytest.mark.django_db
class TestElPeriodoAnterior:
    def test_el_periodo_anterior(self, vender):
        """[CP-1976]"""
        vender(1, en(15, 9), "1000.00", ganancia="200.00")
        vender(2, en(20, 9), "3000.00", ganancia="600.00", anulada=en(10, 10), razon="Devolución")

        anterior = datos_del_informe(*OCTUBRE)["anterior"]
        assert (anterior["desde"], anterior["hasta"]) == SEPTIEMBRE
        assert valores(anterior, CANTIDADES[:3]) == (2, 0, 2)
        assert valores(anterior, IMPORTES) == numeros(
            "4000.00", "800.00", "0.00", "0.00", "800.00", "20.0"
        )

        anterior = datos_del_informe(date(2026, 5, 1), date(2026, 10, 31))["anterior"]
        assert (anterior["desde"], anterior["hasta"]) == (date(2025, 11, 1), date(2026, 4, 30))
        assert valores(anterior, CANTIDADES) == (0, 0, 0, 0, 0, 0)
        assert valores(anterior, IMPORTES) == numeros("0", "0", "0", "0", "0", None)

        anterior = datos_del_informe(date(2027, 1, 1), date(2027, 2, 28))["anterior"]
        assert (anterior["desde"], anterior["hasta"]) == (date(2026, 11, 1), date(2026, 12, 31))

        anterior = datos_del_informe(date(2026, 3, 1), date(2026, 3, 31))["anterior"]
        assert (anterior["desde"], anterior["hasta"]) == (date(2026, 2, 1), date(2026, 2, 28))

    def test_las_variaciones(self, vender):
        """[CP-1977]"""
        claves = ("facturacion", "resultado_neto", "margen_bruto", "ventas_exitosas")

        # Paso 1: 4 exitosas en septiembre y 5 en octubre.
        for numero in range(1, 5):
            vender(numero, en(numero, 9), "2500.00", ganancia="500.00")
        for numero in range(5, 10):
            vender(numero, en(numero, 10), "2500.00", ganancia="650.00")
        variaciones = datos_del_informe(*OCTUBRE)["variaciones"]
        assert valores(variaciones, claves) == numeros("25.0", "62.5", "6.0", "25.0")

        # Paso 2: el resultado neto de septiembre, negativo.
        Venta.objects.all().delete()
        vender(1, en(10, 8), "3000.00", ganancia="1000.00", anulada=en(10, 9))
        vender(2, en(15, 9), "1000.00", ganancia="200.00")
        vender(3, en(15, 10), "2000.00", ganancia="700.00")
        datos = datos_del_informe(*OCTUBRE)
        assert datos["anterior"]["resultado_neto"] == pesos("-2800.00")
        assert valores(datos["variaciones"], claves) == numeros("100.0", "125.0", "15.0", "0.0")

        # Paso 3: nada en septiembre.
        Venta.objects.all().delete()
        vender(1, en(15, 10), "2000.00", ganancia="700.00")
        variaciones = datos_del_informe(*OCTUBRE)["variaciones"]
        assert valores(variaciones, claves) == (None, None, None, None)

        # Paso 4: bajan, con un redondeo lejos del 0.
        Venta.objects.all().delete()
        vender(1, en(15, 9), "8000.00", ganancia="1600.00")
        vender(2, en(15, 10), "7000.00", ganancia="1050.00")
        variaciones = datos_del_informe(*OCTUBRE)["variaciones"]
        assert valores(variaciones, claves) == numeros("-12.5", "-34.4", "-5.0", "0.0")


# ############################################################################
# 4. LOS PRODUCTOS VENDIDOS — D-1062
# ############################################################################


@pytest.mark.django_db
class TestLosProductosVendidos:
    def test_los_productos_vendidos(self, vender, alta):
        """[CP-1978]"""
        herramientas = categoria("Herramientas")
        destornilladores = categoria("Destornilladores", categoria("Manuales", herramientas))
        iluminacion = categoria("Iluminación", categoria("Electricidad"))
        bulonera = categoria("Bulonería")
        clavos = categoria("Clavos y grapas")

        juego = alta("Juego destornilladores x6", "HER0233", destornilladores)
        lampara = alta("Lámpara LED 12 W fría 6500 K", "ELE0230", iluminacion)
        caja = alta(
            'Tornillo autoperf. 8x1" (caja x100)', "BUL0010", bulonera, fraccionado="BUL0010S"
        )
        bolsa = alta(
            'Clavo espiralado Galvanizado 2"', "CLA0002", clavos, "Peso", fraccionado="CLA0002G"
        )
        sueltos, granel = caja.producto_fraccionado, bolsa.producto_fraccionado

        con_renglones(
            vender,
            1,
            en(5, 10),
            [
                (lampara, "10", "3000.00", None, 0, "Lámpara LED 12 W luz fría"),
                (juego, "1", "25000.00"),
            ],
        )
        con_renglones(
            vender,
            2,
            en(25, 10),
            [(lampara, "4", "3000.00"), (caja, "2", "8000.00"), (sueltos, "150", "90.00")],
        )
        con_renglones(
            vender, 3, en(28, 10), [(granel, "2.50", "6400.00"), (juego, "1", "25000.00")]
        )
        con_renglones(vender, 4, en(12, 10), [(juego, "5", "25000.00")], anulada=en(13, 10))
        con_renglones(vender, 5, en(20, 9), [(lampara, "100", "3000.00")], anulada=en(15, 10))

        datos = datos_del_informe(*OCTUBRE)
        assert [fila(producto) for producto in datos["productos"]] == [
            ("HER0233", "Juego destornilladores x6", "Herramientas", 2, pesos("50000.00")),
            ("ELE0230", "Lámpara LED 12 W fría 6500 K", "Electricidad", 14, pesos("42000.00")),
            (
                "CLA0002G",
                'Clavo espiralado Galvanizado 2" - a granel',
                "Clavos y grapas",
                pesos("2.50"),
                pesos("16000.00"),
            ),
            ("BUL0010", 'Tornillo autoperf. 8x1" (caja x100)', "Bulonería", 2, pesos("16000.00")),
            (
                "BUL0010S",
                'Tornillo autoperf. 8x1" (caja x100) - a granel',
                "Bulonería",
                150,
                pesos("13500.00"),
            ),
        ]
        assert [producto["por_peso"] for producto in datos["productos"]] == [
            False,
            False,
            True,
            False,
            False,
        ]
        assert {
            (producto["ventas_con_descuento"], producto["descuento_promedio"])
            for producto in datos["productos"]
        } == {(0, None)}
        assert (datos["ventas_con_descuento"], datos["descuentos_otorgados"]) == (0, pesos("0.00"))
        assert sum(p["facturado"] for p in datos["productos"]) == datos["total"]["facturacion"]
        assert datos["total"]["facturacion"] == pesos("137500.00")

    def test_los_descuentos_de_los_productos(self, vender, alta):
        """[CP-1979]"""
        latex = alta("Latex interior 4 L", "LAT004", categoria("Pinturas"), es_expirable=True)
        tornillos = alta("Caja de tornillos 6x40", "TOR001", categoria("Bulonería"))
        teflon = alta('Cinta teflón 3/4"', "PLO0150", categoria("Plomería"))
        vencimiento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
        verano = DescPorPlazo.crear([latex, tornillos], "Verano", 20, 1, 10, 31, 10)

        con_renglones(
            vender,
            1,
            en(10, 10),
            [
                (latex, "10", "20000.00", vencimiento, 25),
                (latex, "5", "20000.00", verano, 20),
                (tornillos, "2", "2240.00", verano, 20),
            ],
        )
        con_renglones(
            vender, 2, en(15, 10), [(latex, "4", "20000.00"), (tornillos, "3", "2240.00")]
        )
        con_renglones(vender, 3, en(16, 10), [(teflon, "10", "500.00")])
        con_renglones(
            vender, 4, en(18, 10), [(tornillos, "2", "2240.00", verano, 20)], anulada=en(19, 10)
        )

        datos = datos_del_informe(*OCTUBRE)
        por_codigo = {producto["codigo"]: producto for producto in datos["productos"]}
        claves = ("cantidad", "ventas_con_descuento", "descuento_promedio", "facturado")
        assert valores(por_codigo["LAT004"], claves) == (
            19,
            2,
            pesos("23.3"),
            pesos("310000.00"),
        )
        assert valores(por_codigo["TOR001"], claves) == (5, 1, pesos("20.0"), pesos("10304.00"))
        assert valores(por_codigo["PLO0150"], claves) == (10, 0, None, pesos("5000.00"))
        assert datos["ventas_con_descuento"] == 3
        assert datos["descuentos_otorgados"] == pesos("70896.00")


# ############################################################################
# 5. EL RANKING — D-1063
# ############################################################################

VENDIDOS = (
    ("Taladro percutor 650 W", "90000.00"),
    ("Amoladora angular 115 mm", "80000.00"),
    ('Llave de paso 1/2" bronce', "70000.00"),
    ("Martillo galponero 27 mm", "60000.00"),
    ("Juego destornilladores x6", "50000.00"),
    ('Pinza universal 8"', "50000.00"),
    ("Cinta métrica 5 m", "40000.00"),
    ("Rodillo lana 22 cm", "30000.00"),
    ("Pincel cerda N° 20", "20000.00"),
    ('Cinta teflón 3/4"', "10000.00"),
    ("Tarugo Fischer 8 mm (bolsa x100)", "10000.00"),
    ("Lámpara LED 12 W luz fría", "5000.00"),
)


@pytest.mark.django_db
class TestElRanking:
    def test_el_ranking_por_facturacion(self, vender, alta):
        """[CP-1980]"""
        ferreteria = categoria("Ferretería")
        productos = [
            alta(nombre, f"FER{numero:04d}", ferreteria)
            for numero, (nombre, _) in enumerate(VENDIDOS, start=1)
        ]

        def vender_los_primeros(cantidad):
            Venta.objects.all().delete()
            for numero, (producto, (_, facturado)) in enumerate(
                zip(productos[:cantidad], VENDIDOS), start=1
            ):
                con_renglones(vender, numero, en(10, 10), [(producto, "1", facturado)])
            return datos_del_informe(*OCTUBRE)

        datos = vender_los_primeros(12)
        assert nombres(datos["mayor_facturacion"]) == [
            "Taladro percutor 650 W",
            "Amoladora angular 115 mm",
            'Llave de paso 1/2" bronce',
            "Martillo galponero 27 mm",
            "Juego destornilladores x6",
        ]
        assert nombres(datos["menor_facturacion"]) == [
            "Lámpara LED 12 W luz fría",
            'Cinta teflón 3/4"',
            "Tarugo Fischer 8 mm (bolsa x100)",
            "Pincel cerda N° 20",
            "Rodillo lana 22 cm",
        ]

        datos = vender_los_primeros(7)
        assert nombres(datos["mayor_facturacion"]) == [nombre for nombre, _ in VENDIDOS[:5]]
        assert nombres(datos["menor_facturacion"]) == ["Cinta métrica 5 m", 'Pinza universal 8"']

        datos = vender_los_primeros(4)
        assert nombres(datos["mayor_facturacion"]) == [nombre for nombre, _ in VENDIDOS[:4]]
        assert datos["menor_facturacion"] == []


# ############################################################################
# 6. LA FACTURACIÓN POR CATEGORÍA — D-1064
# ############################################################################


@pytest.mark.django_db
class TestLaFacturacionPorCategoria:
    def test_la_facturacion_por_categoria(self, vender, alta):
        """[CP-1981]"""
        herramientas = categoria("Herramientas")
        destornilladores = categoria("Destornilladores", categoria("Manuales", herramientas))
        electricas = categoria("Eléctricas", herramientas)
        iluminacion = categoria("Iluminación", categoria("Electricidad"))

        juego = alta("Juego destornilladores x6", "HER0233", destornilladores)
        taladro = alta("Taladro percutor 650 W", "HER0190", electricas)
        lampara = alta("Lámpara LED 12 W luz fría", "ELE0230", iluminacion)
        caja = alta(
            'Tornillo autoperf. 8x1" (caja x100)',
            "BUL0010",
            categoria("Bulonería"),
            fraccionado="BUL0010S",
        )
        latex = alta("Latex interior 4 L", "LAT004", categoria("Pinturas"))

        con_renglones(
            vender,
            1,
            en(5, 10),
            [(juego, "1", "25000.00"), (taladro, "1", "75000.00"), (lampara, "10", "3000.00")],
        )
        con_renglones(
            vender,
            2,
            en(12, 10),
            [
                (caja, "2", "8000.00"),
                (caja.producto_fraccionado, "150", "90.00"),
                (latex, "10", "15000.00"),
                (latex, "5", "16000.00"),
            ],
        )
        con_renglones(vender, 3, en(20, 10), [(lampara, "5", "3000.00"), (juego, "1", "25000.00")])
        con_renglones(vender, 4, en(22, 10), [(taladro, "1", "75000.00")], anulada=en(23, 10))

        datos = datos_del_informe(*OCTUBRE)
        assert datos["total"]["facturacion"] == pesos("429500.00")
        assert [
            valores(fila_categoria, ("nombre", "items", "facturado", "participacion"))
            for fila_categoria in datos["categorias"]
        ] == [
            ("Pinturas", 1, pesos("230000.00"), pesos("53.6")),
            ("Herramientas", 3, pesos("125000.00"), pesos("29.1")),
            ("Electricidad", 2, pesos("45000.00"), pesos("10.5")),
            ("Bulonería", 2, pesos("29500.00"), pesos("6.9")),
        ]


# ############################################################################
# 7. UN PERÍODO SIN OPERACIONES — D-1065
# ############################################################################


@pytest.mark.django_db
class TestUnPeriodoSinOperaciones:
    def test_un_periodo_sin_operaciones(self, vender, reservar):
        """[CP-1982]"""
        claves = ("facturacion", "resultado_neto", "margen_bruto", "ventas_exitosas")

        # Paso 1: nada en octubre, una venta en septiembre.
        vender(1, en(15, 9), "1000.00", ganancia="200.00")
        datos = datos_del_informe(*OCTUBRE)
        assert datos["sin_operaciones"] is True
        assert valores(datos["total"], CANTIDADES) == (0, 0, 0, 0, 0, 0)
        assert valores(datos["total"], IMPORTES) == numeros("0", "0", "0", "0", "0", None)
        assert (datos["productos"], datos["mayor_facturacion"], datos["menor_facturacion"]) == (
            [],
            [],
            [],
        )
        assert datos["categorias"] == []
        assert (datos["ventas_con_descuento"], datos["descuentos_otorgados"]) == (0, pesos("0.00"))
        assert (datos["ventas"], datos["reservas"]) == ([], [])
        assert valores(datos["variaciones"], claves) == numeros("-100.0", "-100.0", None, "-100.0")

        # Paso 2: solo la anulación de una venta de septiembre.
        Venta.objects.all().delete()
        vender(1, en(20, 9), "3000.00", ganancia="600.00", anulada=en(10, 10))
        datos = datos_del_informe(*OCTUBRE)
        assert datos["sin_operaciones"] is False
        assert valores(datos["total"], CANTIDADES[:3]) == (0, 1, 1)
        assert valores(datos["total"], IMPORTES) == numeros(
            "0.00", "0.00", "0.00", "3000.00", "-3000.00", None
        )
        assert (datos["productos"], datos["mayor_facturacion"], datos["categorias"]) == ([], [], [])

        # Paso 3: solo una reserva anulada.
        Venta.objects.all().delete()
        reservar(1, en(10, 10), "Anulada", en(11, 10))
        datos = datos_del_informe(*OCTUBRE)
        assert datos["sin_operaciones"] is False
        assert datos["total"]["reservas_anuladas"] == 1
        assert datos["productos"] == []

        # Paso 4: nada en tres meses ni antes.
        Reserva.objects.all().delete()
        datos = datos_del_informe(date(2026, 8, 1), date(2026, 10, 31))
        assert datos["sin_operaciones"] is True
        assert len(datos["meses"]) == 3
        for mes in datos["meses"]:
            assert valores(mes, CANTIDADES) == (0, 0, 0, 0, 0, 0)
            assert valores(mes, IMPORTES) == numeros("0", "0", "0", "0", "0", None)
        assert valores(datos["variaciones"], claves) == (None, None, None, None)


# ############################################################################
# 8. LO QUE SE VINCULA — D-1066
# ############################################################################


@pytest.mark.django_db
class TestLoQueSeVincula:
    def test_las_ventas_y_las_reservas_que_se_vinculan(self, vender, reservar):
        """[CP-1983]"""
        vender(1, en(15, 9))
        vender(2, en(5, 10))
        vender(3, en(10, 10), anulada=en(12, 10))
        vender(4, en(20, 9), anulada=en(8, 10))
        vender(5, en(25, 10), anulada=en(3, 11))
        vender(6, en(2, 11))
        reservar(1, en(5, 10, 8), "Confirmada", en(5, 10))
        reservar(2, en(6, 10, 8), "Anulada", en(6, 10))
        reservar(3, en(20, 10))
        reservar(4, en(15, 9, 8), "Confirmada", en(15, 9))

        def codigos(datos):
            return (
                [venta.cod_venta for venta in datos["ventas"]],
                [reserva.cod_reserva for reserva in datos["reservas"]],
            )

        assert codigos(datos_del_informe(*OCTUBRE)) == (
            ["VTA-00000002", "VTA-00000003", "VTA-00000004", "VTA-00000005"],
            ["RVA-00000001", "RVA-00000002"],
        )
        assert codigos(datos_del_informe(date(2026, 10, 1), date(2026, 11, 30))) == (
            ["VTA-00000002", "VTA-00000003", "VTA-00000004", "VTA-00000005", "VTA-00000006"],
            ["RVA-00000001", "RVA-00000002"],
        )
        assert InformeVenta.objects.count() == 0
