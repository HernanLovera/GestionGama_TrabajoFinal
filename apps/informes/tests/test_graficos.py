"""
Pruebas de los gráficos del informe de ventas (paso 3 de informes) — Gestión
Gama.

Pruebas unitarias de graficos_del_informe con los datos armados a mano, con la
forma que devuelve datos_del_informe, y una prueba de integración con ventas
guardadas en la base y el cálculo real. Se lee el SVG como XML: las barras, los
puntos, las porciones, sus colores, sus tamaños y sus textos (D-1078). Las
pruebas no miran la imagen: el aspecto lo revisa el autor en el PDF.

Fuentes: CU-54, CU-55 y las decisiones del autor D-1070 a D-1080
(docs/Informes/pruebas/PRUEBAS_informes_graficos.md), con los números de los
modelos del autor (docs/Informe_Ventas_Modelo.pdf y
docs/Informe_Ventas_Modelo_Rango.pdf).
"""

import math
import re
import xml.etree.ElementTree as ET
from datetime import date
from decimal import Decimal

import pytest

from apps.informes.graficos import graficos_del_informe
from apps.informes.servicios import datos_del_informe

from .test_calculo import alta, categoria, con_renglones, en, vender  # noqa: F401

SVG = "{http://www.w3.org/2000/svg}"
AZUL_OSCURO, GRIS_AZULADO = "#1F3A5F", "#9AA9BB"
AZUL_MEDIO, CELESTE = "#6F93BD", "#B8C4D1"
ANILLO = ("#1F3A5F", "#3D6A99", "#6F93BD", "#9FB7D1", "#C7D4E3", "#8C8C8C")
MENSUALES = {"operaciones", "ingresos", "perdidas", "categorias"}
DE_PERIODO = {"operaciones", "facturacion", "perdidas", "categorias"}

CANTIDADES = (
    "ventas_exitosas",
    "ventas_anuladas",
    "ventas_registradas",
    "reservas_exitosas",
    "reservas_anuladas",
    "reservas_registradas",
)


# ############################################################################
# LOS DATOS, CON LA FORMA DE datos_del_informe (D-1067)
# ############################################################################


def mes(anio, numero, **valores):
    """Los datos de un mes: todo en 0 y sin margen, salvo lo indicado."""
    desde = date(anio, numero, 1)
    siguiente = date(anio + numero // 12, numero % 12 + 1, 1)
    datos = {"desde": desde, "hasta": date.fromordinal(siguiente.toordinal() - 1)}
    datos.update({clave: 0 for clave in CANTIDADES})
    datos.update(
        {
            clave: Decimal("0.00")
            for clave in (
                "facturacion",
                "ganancias",
                "perdidas_bajo_costo",
                "perdidas_anulaciones",
                "resultado_neto",
            )
        }
    )
    datos["margen_bruto"] = None
    datos.update({clave: Decimal(v) if isinstance(v, str) else v for clave, v in valores.items()})
    return datos


def informe(meses, anterior, categorias=()):
    """Los datos de un informe: el total es el único mes, o los meses de un período."""
    total = meses[0] if len(meses) == 1 else mes(2000, 1)
    return {
        "meses": meses,
        "total": total,
        "anterior": anterior,
        "categorias": [
            {"nombre": nombre, "items": 1, "facturado": Decimal(facturado), "participacion": p}
            for nombre, facturado, p in categorias
        ],
    }


def categorias(*filas):
    return [(nombre, facturado, Decimal(p) if p else None) for nombre, facturado, p in filas]


# ############################################################################
# LA LECTURA DEL SVG (D-1078)
# ############################################################################


def leer(svg):
    """El SVG como XML (falla si no es un XML válido)."""
    return ET.fromstring(svg)


def elementos(arbol, etiqueta, clase):
    return [e for e in arbol.iter(f"{SVG}{etiqueta}") if clase in e.get("class", "").split()]


def textos(arbol, clase):
    return ["".join(e.itertext()).strip() for e in elementos(arbol, "text", clase)]


def barras(arbol):
    return elementos(arbol, "rect", "barra")


def colores(figuras, atributo="fill"):
    return [figura.get(atributo).upper() for figura in figuras]


def cero(arbol):
    [linea] = elementos(arbol, "line", "cero")
    return float(linea.get("y1"))


def alto(barra):
    return float(barra.get("height"))


def proporcionales(medidas, valores):
    """Cada medida es el valor por un mismo factor (los valores 0 miden 0)."""
    factores = []
    for medida, valor in zip(medidas, valores, strict=True):
        if valor == 0:
            assert medida == pytest.approx(0, abs=1e-6)
        else:
            factores.append(medida / float(valor))
    assert factores
    assert all(f == pytest.approx(factores[0], rel=1e-3) for f in factores)


def barras_proporcionales(arbol, valores):
    """
    El alto de cada barra es proporcional a su valor: arriba de la línea del 0
    si es positivo y abajo si es negativo.
    """
    linea = cero(arbol)
    lista = barras(arbol)
    proporcionales([alto(b) for b in lista], [abs(v) for v in valores])
    for barra, valor in zip(lista, valores, strict=True):
        y = float(barra.get("y"))
        if valor >= 0:
            assert y + alto(barra) == pytest.approx(linea)
        else:
            assert y == pytest.approx(linea)


def angulo(porcion):
    """El ángulo de la porción: la suma de los arcos exteriores (los que giran hacia adelante)."""
    camino = porcion.get("d")
    total = 0.0
    previo = None
    for comando, numeros in re.findall(r"([MLAZ])([^MLAZ]*)", camino):
        valores = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", numeros)]
        if comando in "ML":
            previo = valores[-2:]
        elif comando == "A":
            radio, grande, giro, fin = valores[0], valores[3], valores[4], valores[5:7]
            cuerda = math.dist(previo, fin)
            # Un arco que termina donde empieza no se dibuja (así lo define SVG).
            if giro == 1 and cuerda > 1e-6:
                arco = 2 * math.asin(min(1.0, cuerda / (2 * radio)))
                total += 2 * math.pi - arco if grande == 1 else arco
            previo = fin
    return total


# ############################################################################
# 1. EL INFORME MENSUAL — D-1071, D-1074, D-1075
# ############################################################################

OCTUBRE = dict(
    ventas_exitosas=186,
    ventas_anuladas=9,
    ventas_registradas=195,
    reservas_exitosas=14,
    reservas_anuladas=3,
    reservas_registradas=17,
    facturacion="13233665.00",
    ganancias="4045167.00",
    resultado_neto="3935617.00",
    perdidas_bajo_costo="48350.00",
    perdidas_anulaciones="61200.00",
)
SEPTIEMBRE = dict(
    ventas_exitosas=171,
    ventas_anuladas=12,
    ventas_registradas=183,
    reservas_exitosas=11,
    reservas_anuladas=2,
    reservas_registradas=13,
    facturacion="11285394.00",
    ganancias="3379520.00",
    resultado_neto="3211220.00",
    perdidas_bajo_costo="72900.00",
    perdidas_anulaciones="95400.00",
)


def mensual(octubre, septiembre, filas=()):
    return informe([mes(2026, 10, **octubre)], mes(2026, 9, **septiembre), filas)


class TestElInformeMensual:
    def test_el_grafico_de_operaciones_del_mensual(self):
        """[CP-1984]"""
        graficos = graficos_del_informe(mensual(OCTUBRE, SEPTIEMBRE))
        assert set(graficos) == MENSUALES

        arbol = leer(graficos["operaciones"])
        valores = [171, 186, 12, 9, 183, 195, 11, 14, 2, 3, 13, 17]
        assert len(barras(arbol)) == 12
        assert colores(barras(arbol)) == [GRIS_AZULADO, AZUL_OSCURO] * 6
        barras_proporcionales(arbol, valores)
        assert textos(arbol, "valor") == [str(v) for v in valores]
        assert textos(arbol, "grupo") == [
            "Ventas exitosas",
            "Ventas anuladas",
            "Ventas registradas",
            "Reservas exitosas",
            "Reservas anuladas",
            "Reservas registradas",
        ]
        assert textos(arbol, "leyenda") == ["Septiembre 2026", "Octubre 2026"]
        assert textos(arbol, "eje") == ["0", "50", "100", "150", "200"]
        assert textos(arbol, "rotulo") == ["Cantidad de operaciones"]

    def test_los_graficos_de_ingresos_y_de_perdidas_del_mensual(self):
        """[CP-1985]"""
        graficos = graficos_del_informe(mensual(OCTUBRE, SEPTIEMBRE))

        arbol = leer(graficos["ingresos"])
        assert textos(arbol, "titulo") == ["Ingresos y resultado"]
        barras_proporcionales(arbol, [11285394, 13233665, 3379520, 4045167, 3211220, 3935617])
        assert colores(barras(arbol)) == [GRIS_AZULADO, AZUL_OSCURO] * 3
        assert textos(arbol, "valor") == [
            "$ 11,29 M",
            "$ 13,23 M",
            "$ 3,38 M",
            "$ 4,05 M",
            "$ 3,21 M",
            "$ 3,94 M",
        ]
        assert textos(arbol, "grupo") == [
            "Facturación total",
            "Ganancias totales",
            "Resultado neto",
        ]
        assert textos(arbol, "eje") == [
            "0",
            "$ 2,5 M",
            "$ 5,0 M",
            "$ 7,5 M",
            "$ 10,0 M",
            "$ 12,5 M",
            "$ 15,0 M",
        ]

        arbol = leer(graficos["perdidas"])
        assert textos(arbol, "titulo") == ["Pérdidas (escala propia)"]
        barras_proporcionales(arbol, [72900, 48350, 95400, 61200])
        assert textos(arbol, "valor") == ["$ 72.900", "$ 48.350", "$ 95.400", "$ 61.200"]
        assert textos(arbol, "grupo") == [
            "Pérdidas por ventas bajo costo",
            "Pérdidas por anulaciones",
        ]
        assert textos(arbol, "eje") == [
            "0",
            "$ 20 mil",
            "$ 40 mil",
            "$ 60 mil",
            "$ 80 mil",
            "$ 100 mil",
        ]

    def test_los_valores_negativos(self):
        """[CP-1986]"""
        octubre = dict(
            facturacion="20000.00",
            ganancias="4000.00",
            resultado_neto="-2884.00",
            perdidas_bajo_costo="300.00",
            perdidas_anulaciones="-400.00",
        )
        septiembre = dict(facturacion="4000.00", ganancias="800.00", resultado_neto="800.00")
        graficos = graficos_del_informe(mensual(octubre, septiembre))

        arbol = leer(graficos["ingresos"])
        barras_proporcionales(arbol, [4000, 20000, 800, 4000, 800, -2884])
        assert textos(arbol, "valor") == [
            "$ 4.000",
            "$ 20.000",
            "$ 800",
            "$ 4.000",
            "$ 800",
            "−$ 2.884",
        ]
        assert textos(arbol, "eje") == [
            "−$ 5 mil",
            "0",
            "$ 5 mil",
            "$ 10 mil",
            "$ 15 mil",
            "$ 20 mil",
        ]

        arbol = leer(graficos["perdidas"])
        barras_proporcionales(arbol, [0, 300, 0, -400])
        assert textos(arbol, "valor") == ["$ 0", "$ 300", "$ 0", "−$ 400"]
        assert textos(arbol, "eje") == ["−$ 400", "−$ 200", "0", "$ 200", "$ 400"]


# ############################################################################
# 2. EL INFORME POR PERÍODO — D-1072, D-1074, D-1075
# ############################################################################

MAYO_A_OCTUBRE = range(5, 11)
FACTURACION = ("9184560", "9602315", "10148730", "10735480", "11285394", "13233665")
NETO = ("2602353", "2755374", "2780937", "3039789", "3211220", "3935617")
BAJO_COSTO = ("61300", "54800", "88450", "69200", "72900", "48350")
ANULACIONES = ("42800", "38900", "121600", "73500", "95400", "61200")


def de_mayo_a_octubre(cambios=None):
    """Los meses del modelo por período, con los cambios indicados (mes: {dato: valor})."""
    meses = []
    for i, numero in enumerate(MAYO_A_OCTUBRE):
        datos = dict(
            facturacion=FACTURACION[i],
            resultado_neto=NETO[i],
            perdidas_bajo_costo=BAJO_COSTO[i],
            perdidas_anulaciones=ANULACIONES[i],
        )
        datos.update((cambios or {}).get(numero, {}))
        meses.append(mes(2026, numero, **datos))
    return informe(meses, mes(2025, 11))


class TestElInformePorPeriodo:
    def test_la_evolucion_de_operaciones(self):
        """[CP-1987]"""
        datos = informe(
            [
                mes(2026, 8, ventas_exitosas=2, reservas_exitosas=1),
                mes(2026, 9),
                mes(2026, 10, ventas_exitosas=2, ventas_anuladas=1),
            ],
            mes(2026, 5),
        )
        graficos = graficos_del_informe(datos)
        assert set(graficos) == DE_PERIODO

        arbol = leer(graficos["operaciones"])
        valores = [2, 0, 1, 0, 0, 0, 2, 1, 0]
        assert len(barras(arbol)) == 9
        assert colores(barras(arbol)) == [AZUL_OSCURO, AZUL_MEDIO, CELESTE] * 3
        barras_proporcionales(arbol, valores)
        assert textos(arbol, "valor") == [str(v) for v in valores]
        assert textos(arbol, "grupo") == ["Ago 2026", "Sep 2026", "Oct 2026"]
        assert textos(arbol, "leyenda") == [
            "Ventas exitosas",
            "Ventas anuladas",
            "Reservas exitosas",
        ]
        assert textos(arbol, "eje") == ["0", "1", "2"]

    def test_la_evolucion_de_facturacion_y_resultado_neto(self):
        """[CP-1988]"""
        arbol = leer(graficos_del_informe(de_mayo_a_octubre())["facturacion"])
        lineas = elementos(arbol, "polyline", "linea")
        assert colores(lineas, "stroke") == [AZUL_OSCURO, AZUL_MEDIO]
        puntos = elementos(arbol, "circle", "punto")
        assert len(puntos) == 12
        linea = cero(arbol)
        alturas = [linea - float(p.get("cy")) for p in puntos]
        proporcionales(alturas, [int(v) for v in FACTURACION + NETO])
        assert textos(arbol, "valor") == [
            "$ 9,18 M",
            "$ 9,60 M",
            "$ 10,15 M",
            "$ 10,74 M",
            "$ 11,29 M",
            "$ 13,23 M",
            "$ 2,60 M",
            "$ 2,76 M",
            "$ 2,78 M",
            "$ 3,04 M",
            "$ 3,21 M",
            "$ 3,94 M",
        ]
        assert textos(arbol, "grupo") == [
            "May 2026",
            "Jun 2026",
            "Jul 2026",
            "Ago 2026",
            "Sep 2026",
            "Oct 2026",
        ]
        assert textos(arbol, "leyenda") == ["Facturación total", "Resultado neto"]
        assert textos(arbol, "eje") == [
            "0",
            "$ 2,5 M",
            "$ 5,0 M",
            "$ 7,5 M",
            "$ 10,0 M",
            "$ 12,5 M",
            "$ 15,0 M",
        ]

        arbol = leer(
            graficos_del_informe(de_mayo_a_octubre({7: {"resultado_neto": "-1500000"}}))[
                "facturacion"
            ]
        )
        julio = elementos(arbol, "circle", "punto")[8]
        assert float(julio.get("cy")) > cero(arbol)
        assert textos(arbol, "valor")[8] == "−$ 1,50 M"
        assert textos(arbol, "eje")[0] == "−$ 2,5 M"

    def test_la_evolucion_de_perdidas(self):
        """[CP-1989]"""
        arbol = leer(graficos_del_informe(de_mayo_a_octubre())["perdidas"])
        valores = [int(v) for par in zip(BAJO_COSTO, ANULACIONES) for v in par]
        assert len(barras(arbol)) == 12
        assert colores(barras(arbol)) == [AZUL_MEDIO, AZUL_OSCURO] * 6
        barras_proporcionales(arbol, valores)
        assert textos(arbol, "valor") == [
            "61 mil",
            "43 mil",
            "55 mil",
            "39 mil",
            "88 mil",
            "122 mil",
            "69 mil",
            "74 mil",
            "73 mil",
            "95 mil",
            "48 mil",
            "61 mil",
        ]
        assert textos(arbol, "leyenda") == [
            "Pérdidas por ventas bajo costo",
            "Pérdidas por anulaciones",
        ]
        assert textos(arbol, "eje") == [
            "0",
            "$ 25 mil",
            "$ 50 mil",
            "$ 75 mil",
            "$ 100 mil",
            "$ 125 mil",
        ]

        cambios = {5: {"perdidas_bajo_costo": "1250000"}, 6: {"perdidas_anulaciones": "400"}}
        arbol = leer(graficos_del_informe(de_mayo_a_octubre(cambios))["perdidas"])
        assert textos(arbol, "valor")[0] == "$ 1,25 M"
        assert textos(arbol, "valor")[3] == "$ 400"


# ############################################################################
# 3. EL ANILLO DE CATEGORÍAS — D-1073
# ############################################################################


class TestElAnillo:
    def test_el_anillo_con_seis_categorias(self):
        """[CP-1990]"""
        filas = categorias(
            ("Electricidad", "3959552.00", "29.9"),
            ("Pinturas & <Barnices>", "3203775.00", "24.2"),
            ("Plomería", "1774698.00", "13.4"),
            ("Bulonería", "1581242.00", "11.9"),
            ("Herramientas", "1498326.00", "11.3"),
            ("Construcción", "1216072.00", "9.2"),
        )
        arbol = leer(graficos_del_informe(mensual(OCTUBRE, SEPTIEMBRE, filas))["categorias"])
        porciones = elementos(arbol, "path", "porcion")
        assert colores(porciones) == list(ANILLO)
        angulos = [angulo(p) for p in porciones]
        proporcionales(angulos, [float(facturado) for _, facturado, _ in filas])
        assert sum(angulos) == pytest.approx(2 * math.pi, rel=1e-3)
        assert textos(arbol, "leyenda") == [
            "Electricidad — 29,9 %",
            "Pinturas & <Barnices> — 24,2 %",
            "Plomería — 13,4 %",
            "Bulonería — 11,9 %",
            "Herramientas — 11,3 %",
            "Construcción — 9,2 %",
        ]

        # Paso 2: una porción de más de media vuelta.
        filas = categorias(
            ("Herramientas", "70000.00", "70.0"), ("Electricidad", "30000.00", "30.0")
        )
        arbol = leer(graficos_del_informe(mensual(OCTUBRE, SEPTIEMBRE, filas))["categorias"])
        angulos = [angulo(p) for p in elementos(arbol, "path", "porcion")]
        proporcionales(angulos, [70000, 30000])
        assert sum(angulos) == pytest.approx(2 * math.pi, rel=1e-3)

        # Paso 3: una sola categoría, la vuelta entera.
        filas = categorias(("Herramientas", "50000.00", "100.0"))
        arbol = leer(graficos_del_informe(mensual(OCTUBRE, SEPTIEMBRE, filas))["categorias"])
        [porcion] = elementos(arbol, "path", "porcion")
        assert angulo(porcion) == pytest.approx(2 * math.pi, rel=1e-3)
        assert textos(arbol, "leyenda") == ["Herramientas — 100,0 %"]

    def test_el_anillo_con_mas_de_seis_categorias(self):
        """[CP-1991]"""
        filas = categorias(
            ("Electricidad", "30000.00", "30.0"),
            ("Pinturas", "20000.00", "20.0"),
            ("Plomería", "15000.00", "15.0"),
            ("Bulonería", "12000.00", "12.0"),
            ("Herramientas manuales", "10000.00", "10.0"),
            ("Construcción", "6000.00", "6.0"),
            ("Jardinería", "4000.00", "4.0"),
            ("Adhesivos y selladores", "3000.00", "3.0"),
        )
        octubre = dict(OCTUBRE, facturacion="100000.00")
        arbol = leer(graficos_del_informe(mensual(octubre, SEPTIEMBRE, filas))["categorias"])
        porciones = elementos(arbol, "path", "porcion")
        assert len(porciones) == 6
        assert colores(porciones)[-1] == "#8C8C8C"
        proporcionales([angulo(p) for p in porciones], [30000, 20000, 15000, 12000, 10000, 13000])
        assert textos(arbol, "leyenda") == [
            "Electricidad — 30,0 %",
            "Pinturas — 20,0 %",
            "Plomería — 15,0 %",
            "Bulonería — 12,0 %",
            "Herramientas manuales — 10,0 %",
            "Otras — 13,0 %",
        ]

        octubre = dict(OCTUBRE, facturacion="97000.00")
        arbol = leer(graficos_del_informe(mensual(octubre, SEPTIEMBRE, filas[:7]))["categorias"])
        porciones = elementos(arbol, "path", "porcion")
        assert len(porciones) == 6
        proporcionales([angulo(p) for p in porciones], [30000, 20000, 15000, 12000, 10000, 10000])
        assert textos(arbol, "leyenda")[-1] == "Otras — 10,3 %"


# ############################################################################
# 4. SIN DATOS — D-1077
# ############################################################################


class TestSinDatos:
    def test_los_graficos_sin_ventas(self):
        """[CP-1992]"""
        graficos = graficos_del_informe(mensual({}, {}))
        assert graficos["categorias"] is None

        arbol = leer(graficos["operaciones"])
        assert len(barras(arbol)) == 12
        assert {alto(b) for b in barras(arbol)} == {0}
        assert textos(arbol, "valor") == ["0"] * 12
        assert textos(arbol, "eje") == ["0", "1", "2", "3", "4", "5"]

        arbol = leer(graficos["ingresos"])
        assert {alto(b) for b in barras(arbol)} == {0}
        assert textos(arbol, "valor") == ["$ 0"] * 6
        assert textos(arbol, "eje") == ["0", "$ 1 mil", "$ 2 mil", "$ 3 mil", "$ 4 mil", "$ 5 mil"]

        septiembre = dict(
            ventas_exitosas=1,
            ventas_registradas=1,
            facturacion="1000.00",
            ganancias="200.00",
            resultado_neto="200.00",
        )
        arbol = leer(graficos_del_informe(mensual({}, septiembre))["ingresos"])
        septiembre_barras, octubre_barras = barras(arbol)[0::2], barras(arbol)[1::2]
        assert all(alto(b) > 0 for b in septiembre_barras)
        assert {alto(b) for b in octubre_barras} == {0}
        assert textos(arbol, "valor") == ["$ 1.000", "$ 0", "$ 200", "$ 0", "$ 200", "$ 0"]


# ############################################################################
# 5. DESDE LAS VENTAS — D-1070
# ############################################################################


@pytest.mark.django_db
class TestDesdeLasVentas:
    def test_los_graficos_desde_las_ventas_registradas(self, vender, alta):  # noqa: F811
        """[CP-1993]"""
        taladro = alta("Taladro percutor 650 W", "HER0190", categoria("Herramientas"))
        con_renglones(vender, 1, en(15, 9), [(taladro, "1", "1000.00")], ganancia="200.00")
        con_renglones(vender, 2, en(10, 10), [(taladro, "2", "1500.00")], ganancia="900.00")

        graficos = graficos_del_informe(datos_del_informe(date(2026, 10, 1), date(2026, 10, 31)))
        assert set(graficos) == MENSUALES
        for svg in graficos.values():
            leer(svg)
        assert textos(leer(graficos["ingresos"]), "valor") == [
            "$ 1.000",
            "$ 3.000",
            "$ 200",
            "$ 900",
            "$ 200",
            "$ 900",
        ]
        assert textos(leer(graficos["categorias"]), "leyenda") == ["Herramientas — 100,0 %"]

        graficos = graficos_del_informe(datos_del_informe(date(2026, 9, 1), date(2026, 10, 31)))
        assert set(graficos) == DE_PERIODO
        arbol = leer(graficos["facturacion"])
        assert textos(arbol, "grupo") == ["Sep 2026", "Oct 2026"]
        assert textos(arbol, "valor") == ["1 mil", "3 mil", "$ 200", "$ 900"]
