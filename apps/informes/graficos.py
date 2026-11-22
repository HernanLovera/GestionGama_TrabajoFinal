"""
Gráficos del informe de ventas, en SVG.

Cada gráfico se arma como texto SVG a partir de los datos que calcula
servicios.datos_del_informe, para incrustarlo en el HTML del PDF. Las barras,
los puntos y las porciones son proporcionales a sus valores; los números se
escriben como en los modelos del informe.
"""

import math
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, Decimal
from html import escape

AZUL_OSCURO = "#1F3A5F"
GRIS_AZULADO = "#9AA9BB"
AZUL_MEDIO = "#6F93BD"
CELESTE = "#B8C4D1"
ANILLO = ("#1F3A5F", "#3D6A99", "#6F93BD", "#9FB7D1", "#C7D4E3", "#8C8C8C")
TEXTO, EJES, ESCALA, CERO = "#333333", "#999999", "#E5E5E5", "#666666"

MESES = (
    "Enero",
    "Febrero",
    "Marzo",
    "Abril",
    "Mayo",
    "Junio",
    "Julio",
    "Agosto",
    "Septiembre",
    "Octubre",
    "Noviembre",
    "Diciembre",
)
MILLON, MIL = Decimal("1000000"), Decimal("1000")


def graficos_del_informe(datos):
    """
    Los gráficos del informe, como texto SVG.

    Recibe: lo que devuelve datos_del_informe.
    Devuelve: un diccionario con el SVG de cada gráfico. Si el período es de un
    mes (el informe mensual): `operaciones`, `ingresos`, `perdidas` y
    `categorias`; si es de varios meses: `operaciones`, `facturacion`,
    `perdidas` y `categorias`. Sin categorías (no hubo ventas exitosas),
    `categorias` es None.
    """
    if len(datos["meses"]) == 1:
        graficos = _mensuales(datos["total"], datos["anterior"])
    else:
        graficos = _de_periodo(datos["meses"])
    graficos["categorias"] = _anillo(datos["categorias"])
    return graficos


def _mensuales(actual, anterior):
    """El mes del informe contra el mes anterior, en los tres gráficos de barras."""
    series = (
        (_nombre_del_mes(anterior["desde"]), GRIS_AZULADO),
        (_nombre_del_mes(actual["desde"]), AZUL_OSCURO),
    )

    def grupos(claves):
        return [[anterior[clave], actual[clave]] for clave in claves]

    return {
        "operaciones": _barras(
            [
                "Ventas exitosas",
                "Ventas anuladas",
                "Ventas registradas",
                "Reservas exitosas",
                "Reservas anuladas",
                "Reservas registradas",
            ],
            series,
            grupos(
                (
                    "ventas_exitosas",
                    "ventas_anuladas",
                    "ventas_registradas",
                    "reservas_exitosas",
                    "reservas_anuladas",
                    "reservas_registradas",
                )
            ),
            ancho=760,
            cantidades=True,
            rotulo="Cantidad de operaciones",
        ),
        "ingresos": _barras(
            ["Facturación total", "Ganancias totales", "Resultado neto"],
            series,
            grupos(("facturacion", "ganancias", "resultado_neto")),
            ancho=370,
            titulo="Ingresos y resultado",
        ),
        "perdidas": _barras(
            ["Pérdidas por ventas bajo costo", "Pérdidas por anulaciones"],
            series,
            grupos(("perdidas_bajo_costo", "perdidas_anulaciones")),
            ancho=370,
            titulo="Pérdidas (escala propia)",
            con_leyenda=False,
        ),
    }


def _de_periodo(meses):
    """La evolución mes por mes: operaciones, facturación y resultado neto, y pérdidas."""
    nombres = [_mes_abreviado(mes["desde"]) for mes in meses]

    def por_mes(claves):
        return [[mes[clave] for clave in claves] for mes in meses]

    return {
        "operaciones": _barras(
            nombres,
            (
                ("Ventas exitosas", AZUL_OSCURO),
                ("Ventas anuladas", AZUL_MEDIO),
                ("Reservas exitosas", CELESTE),
            ),
            por_mes(("ventas_exitosas", "ventas_anuladas", "reservas_exitosas")),
            ancho=760,
            cantidades=True,
            rotulo="Cantidad de operaciones",
        ),
        "facturacion": _lineas(
            nombres,
            (("Facturación total", AZUL_OSCURO), ("Resultado neto", AZUL_MEDIO)),
            [
                [mes["facturacion"] for mes in meses],
                [mes["resultado_neto"] for mes in meses],
            ],
        ),
        "perdidas": _barras(
            nombres,
            (
                ("Pérdidas por ventas bajo costo", AZUL_MEDIO),
                ("Pérdidas por anulaciones", AZUL_OSCURO),
            ),
            por_mes(("perdidas_bajo_costo", "perdidas_anulaciones")),
            ancho=760,
            en_miles=True,
        ),
    }


# ############################################################################
# LOS NÚMEROS Y LA ESCALA
# ############################################################################


def _nombre_del_mes(dia):
    return f"{MESES[dia.month - 1]} {dia.year}"


def _mes_abreviado(dia):
    return f"{MESES[dia.month - 1][:3]} {dia.year}"


def _con_puntos(entero):
    """Un entero con el punto como separador de miles."""
    return f"{entero:,}".replace(",", ".")


def _decimales(valor, cantidad):
    """Un número con `cantidad` decimales, coma decimal y punto de miles."""
    redondeado = valor.quantize(Decimal(1).scaleb(-cantidad), rounding=ROUND_HALF_UP)
    entero, _, fraccion = f"{redondeado:f}".partition(".")
    return _con_puntos(int(entero)) + (f",{fraccion}" if fraccion else "")


def _monto(valor, en_miles=False):
    """
    El número de una barra o un punto: en millones con dos decimales desde un
    millón; entre mil y un millón, completo o en miles (sin el $); de menos de
    mil, completo. Los negativos, con el signo adelante.
    """
    valor = Decimal(valor)
    signo, absoluto = ("−" if valor < 0 else ""), abs(valor)
    if absoluto >= MILLON:
        return f"{signo}$ {_decimales(absoluto / MILLON, 2)} M"
    if absoluto >= MIL and en_miles:
        return f"{signo}{_decimales(absoluto / MIL, 0)} mil"
    return f"{signo}$ {_decimales(absoluto, 0)}"


def _marca(valor, paso, cantidades):
    """El texto de una marca de la escala."""
    if valor == 0:
        return "0"
    if cantidades:
        return _decimales(valor, 0)
    signo, absoluto = ("−" if valor < 0 else ""), abs(valor)
    if absoluto >= MILLON:
        decimales = 0 if paso % MILLON == 0 else 1
        return f"{signo}$ {_decimales(absoluto / MILLON, decimales)} M"
    if absoluto >= MIL:
        decimales = 0 if absoluto % MIL == 0 else 1
        return f"{signo}$ {_decimales(absoluto / MIL, decimales)} mil"
    return f"{signo}$ {_decimales(absoluto, 0)}"


def _escala(valores, cantidades):
    """
    Desde dónde, hasta dónde y de a cuánto va el eje: el intervalo es el menor
    de 1, 2, 2,5 o 5 por una potencia de 10 que cubre la sexta parte de la
    distancia entre el valor más bajo (o 0) y el más alto (o 0).
    """
    valores = [Decimal(valor) for valor in valores]
    alto, bajo = max(max(valores), Decimal(0)), min(min(valores), Decimal(0))
    if alto == bajo:
        paso = Decimal(1) if cantidades else MIL
        return Decimal(0), 5 * paso, paso

    crudo = (alto - bajo) / 6
    potencia = Decimal(10) ** crudo.adjusted()
    paso = next(f * potencia for f in (1, 2, Decimal("2.5"), 5, 10) if f * potencia >= crudo)
    if cantidades:
        paso = max(paso, Decimal(1))
    arriba = (alto / paso).to_integral_value(rounding=ROUND_CEILING) * paso
    abajo = (bajo / paso).to_integral_value(rounding=ROUND_FLOOR) * paso
    return abajo, arriba, paso


# ############################################################################
# EL DIBUJO
# ############################################################################


def _svg(ancho, alto, contenido):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" class="grafico" viewBox="0 0 {ancho} {alto}" '
        f'font-family="Arial, Helvetica, sans-serif" font-size="11" fill="{TEXTO}">'
        + "".join(contenido)
        + "</svg>"
    )


def _texto(clase, x, y, contenido, ancla="middle", extra=""):
    return (
        f'<text class="{clase}" x="{x:.2f}" y="{y:.2f}" text-anchor="{ancla}"{extra}>'
        f"{escape(contenido)}</text>"
    )


def _ejes(valores, cantidades, izquierda, derecha, arriba_y, abajo_y):
    """
    La escala con sus marcas y la línea del 0. Devuelve los elementos y una
    función que da la posición vertical de un valor.
    """
    abajo, arriba, paso = _escala(valores, cantidades)
    factor = (abajo_y - arriba_y) / float(arriba - abajo)

    def posicion(valor):
        return abajo_y - float(Decimal(valor) - abajo) * factor

    elementos = []
    marca = abajo
    while marca <= arriba:
        y = posicion(marca)
        if marca != 0:
            elementos.append(
                f'<line class="escala" x1="{izquierda}" y1="{y:.2f}" x2="{derecha}" '
                f'y2="{y:.2f}" stroke="{ESCALA}"/>'
            )
        elementos.append(
            _texto("eje", izquierda - 6, y + 4, _marca(marca, paso, cantidades), "end")
        )
        marca += paso
    elementos.append(
        f'<line class="cero" x1="{izquierda}" y1="{posicion(0):.2f}" x2="{derecha}" '
        f'y2="{posicion(0):.2f}" stroke="{CERO}"/>'
    )
    elementos.append(
        f'<line class="lado" x1="{izquierda}" y1="{arriba_y}" x2="{izquierda}" '
        f'y2="{abajo_y}" stroke="{EJES}"/>'
    )
    return elementos, posicion


def _leyenda(series, derecha, y=14):
    """Una muestra de color y el nombre de cada serie, arriba a la derecha."""
    # Cada serie ocupa la muestra, un espacio y su nombre (unos 6 px por letra).
    x = derecha - sum(16 + 6 * len(nombre) + 14 for nombre, _ in series)
    elementos = []
    for nombre, color in series:
        elementos.append(
            f'<rect class="muestra" x="{x:.2f}" y="{y - 5}" width="12" height="9" '
            f'fill="{color}"/>'
        )
        elementos.append(_texto("leyenda", x + 16, y + 4, nombre, "start"))
        x += 16 + 6 * len(nombre) + 14
    return elementos


def _encabezado(titulo, rotulo, alto):
    elementos = []
    if titulo:
        elementos.append(_texto("titulo", 8, 14, titulo, "start"))
    if rotulo:
        elementos.append(
            _texto(
                "rotulo", 14, alto / 2, rotulo, extra=f' transform="rotate(-90 14 {alto / 2:.2f})"'
            )
        )
    return elementos


def _barras(
    grupos,
    series,
    valores,
    ancho,
    cantidades=False,
    en_miles=False,
    titulo=None,
    rotulo=None,
    con_leyenda=True,
):
    """
    Barras agrupadas: un grupo por nombre, una barra por serie (con su color),
    con su número encima (o debajo, si es negativa).
    """
    # Los gráficos que van de a dos por fila son angostos: menos margen,
    # barras más anchas y números más chicos, para que no se pisen.
    alto, angosto = 280, ancho < 500
    izquierda, derecha = (58 if angosto else 78), ancho - 8
    arriba_y, abajo_y = 46, alto - 46
    contenido = _encabezado(titulo, rotulo, alto)
    if con_leyenda:
        contenido += _leyenda(series, derecha)
    ejes, posicion = _ejes(
        [valor for grupo in valores for valor in grupo],
        cantidades,
        izquierda,
        derecha,
        arriba_y,
        abajo_y,
    )
    contenido += ejes

    cero = posicion(0)
    del_grupo = (derecha - izquierda) / len(grupos)
    ocupado = 0.84 if angosto else 0.7
    de_la_barra = del_grupo * ocupado / len(series)
    letra = 8.5 if angosto else (9 if len(grupos) * len(series) > 8 else 10)
    for i, (nombre, grupo) in enumerate(zip(grupos, valores, strict=True)):
        for j, ((_, color), valor) in enumerate(zip(series, grupo, strict=True)):
            x = izquierda + i * del_grupo + del_grupo * (1 - ocupado) / 2 + j * de_la_barra
            y = posicion(valor)
            arriba, medida = (y, cero - y) if valor >= 0 else (cero, y - cero)
            contenido.append(
                f'<rect class="barra" x="{x:.2f}" y="{arriba:.2f}" width="{de_la_barra:.2f}" '
                f'height="{medida:.2f}" fill="{color}"/>'
            )
            numero = _decimales(Decimal(valor), 0) if cantidades else _monto(valor, en_miles)
            y_numero = arriba - 4 if valor >= 0 else arriba + medida + 11
            contenido.append(
                _texto(
                    "valor", x + de_la_barra / 2, y_numero, numero, extra=f' font-size="{letra}"'
                )
            )
        centro = izquierda + (i + 0.5) * del_grupo
        contenido.append(_nombre_de_grupo(centro, abajo_y + 20, nombre, del_grupo))
    return _svg(ancho, alto, contenido)


def _nombre_de_grupo(centro, y, nombre, ancho):
    """
    El nombre de un grupo, centrado; si no entra en el ancho del grupo (unos
    5,6 px por letra), en dos renglones cortados en un espacio.
    """
    palabras = nombre.split(" ")
    if len(nombre) * 5.6 <= ancho - 4 or len(palabras) == 1:
        return _texto("grupo", centro, y, nombre)
    mitad = min(
        range(1, len(palabras)),
        key=lambda i: abs(len(" ".join(palabras[:i])) - len(" ".join(palabras[i:]))),
    )
    primero, segundo = " ".join(palabras[:mitad]), " ".join(palabras[mitad:])
    # El espacio al final del primer renglón deja el nombre entero al leer el texto.
    return (
        f'<text class="grupo" x="{centro:.2f}" y="{y - 6:.2f}" text-anchor="middle">'
        f'<tspan x="{centro:.2f}">{escape(primero)} </tspan>'
        f'<tspan x="{centro:.2f}" dy="12">{escape(segundo)}</tspan></text>'
    )


def _lineas(grupos, series, valores, ancho=760):
    """Una línea por serie, con un punto por grupo y su número encima."""
    alto = 280
    izquierda, derecha, arriba_y, abajo_y = 78, ancho - 8, 46, alto - 46
    contenido = _leyenda(series, derecha)
    ejes, posicion = _ejes(
        [valor for serie in valores for valor in serie],
        False,
        izquierda,
        derecha,
        arriba_y,
        abajo_y,
    )
    contenido += ejes

    del_grupo = (derecha - izquierda) / len(grupos)
    xs = [izquierda + (i + 0.5) * del_grupo for i in range(len(grupos))]
    for (_, color), serie in zip(series, valores, strict=True):
        puntos = [(x, posicion(valor)) for x, valor in zip(xs, serie, strict=True)]
        contenido.append(
            f'<polyline class="linea" fill="none" stroke="{color}" stroke-width="2" points="'
            + " ".join(f"{x:.2f},{y:.2f}" for x, y in puntos)
            + '"/>'
        )
        for (x, y), valor in zip(puntos, serie, strict=True):
            contenido.append(
                f'<circle class="punto" cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}"/>'
            )
            contenido.append(
                _texto("valor", x, y - 9, _monto(valor, True), extra=' font-size="10"')
            )
    for x, nombre in zip(xs, grupos, strict=True):
        contenido.append(_texto("grupo", x, abajo_y + 20, nombre))
    return _svg(ancho, alto, contenido)


def _anillo(categorias):
    """
    Una porción por categoría, en orden, con su ángulo proporcional a lo
    facturado; con más de seis, las cinco primeras y "Otras". Sin categorías,
    no hay gráfico.
    """
    if not categorias:
        return None
    total = sum(categoria["facturado"] for categoria in categorias)
    porciones = [
        (categoria["nombre"], categoria["facturado"], categoria["participacion"])
        for categoria in categorias
    ]
    if len(porciones) > 6:
        resto = sum(facturado for _, facturado, _ in porciones[5:])
        otras = (resto / total * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        porciones = porciones[:5] + [("Otras", resto, otras)]

    ancho, alto, cx, cy, exterior, interior = 760, 260, 250, 130, 100, 60
    contenido, inicio = [], -math.pi / 2
    # La sexta porción, la de "Otras" cuando hay más de seis, es siempre gris.
    for i, (nombre, facturado, porcentaje) in enumerate(porciones):
        color = ANILLO[i]
        giro = 2 * math.pi * float(facturado / total)
        contenido.append(
            f'<path class="porcion" d="{_porcion(cx, cy, exterior, interior, inicio, giro)}" '
            f'fill="{color}" stroke="#FFFFFF" stroke-width="1"/>'
        )
        inicio += giro
        y = 60 + i * 24
        contenido.append(
            f'<rect class="muestra" x="440" y="{y - 9}" width="22" height="10" fill="{color}"/>'
        )
        contenido.append(
            _texto("leyenda", 472, y, f"{nombre} — {_decimales(porcentaje, 1)} %", "start")
        )
    return _svg(ancho, alto, contenido)


def _porcion(cx, cy, exterior, interior, inicio, giro):
    """El camino de una porción del anillo; una porción de la vuelta entera, en dos mitades."""

    def punto(radio, angulo):
        return f"{cx + radio * math.cos(angulo):.3f} {cy + radio * math.sin(angulo):.3f}"

    if giro >= 2 * math.pi - 1e-9:
        medio = inicio + math.pi
        return (
            f"M {punto(exterior, inicio)} "
            f"A {exterior} {exterior} 0 0 1 {punto(exterior, medio)} "
            f"A {exterior} {exterior} 0 0 1 {punto(exterior, inicio)} "
            f"L {punto(interior, inicio)} "
            f"A {interior} {interior} 0 0 0 {punto(interior, medio)} "
            f"A {interior} {interior} 0 0 0 {punto(interior, inicio)} Z"
        )
    fin = inicio + giro
    grande = 1 if giro > math.pi else 0
    return (
        f"M {punto(exterior, inicio)} "
        f"A {exterior} {exterior} 0 {grande} 1 {punto(exterior, fin)} "
        f"L {punto(interior, fin)} "
        f"A {interior} {interior} 0 {grande} 0 {punto(interior, inicio)} Z"
    )
