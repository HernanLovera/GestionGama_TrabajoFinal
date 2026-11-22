"""
El HTML del informe de ventas, a partir del cual WeasyPrint arma el PDF.

La plantilla informes/informe.html es la base fija del informe (el encabezado,
el pie, las secciones, las columnas y los estilos); acá solo se completa con
los datos del período, ya escritos como texto, y con los gráficos.
"""

from decimal import Decimal

from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone

from .graficos import _con_puntos, _decimales, _mes_abreviado, _nombre_del_mes

LOGO = settings.BASE_DIR / "static" / "img" / "icono_gestiongama_1024.png"
SIN_DATO = "—"


def html_del_informe(datos, graficos, codigo, fecha_hora, usuario):
    """
    Completa la plantilla del informe.

    Recibe: los datos (datos_del_informe), los gráficos (graficos_del_informe),
    el código, la fecha y hora de creación y el usuario que lo pidió (None en
    el automático).
    Devuelve: el HTML del informe.
    """
    mensual = len(datos["meses"]) == 1
    total, anterior = datos["total"], datos["anterior"]
    contra = "vs. mes anterior" if mensual else "vs. período anterior"
    fecha = timezone.localtime(fecha_hora).strftime("%d/%m/%Y %H:%M")
    if usuario is None:
        pie = f"Generado por GestionGama+ · {fecha} · Generación automática"
    else:
        pie = (
            f"Generado por GestionGama+ · Solicitud manual · {fecha} · "
            f"Usuario: {usuario.nombre_usuario} {usuario.apellido_usuario}"
        )

    contexto = {
        "codigo": codigo,
        "logo": LOGO.as_uri(),
        "mensual": mensual,
        "titulo": "INFORME MENSUAL DE VENTAS" if mensual else "INFORME DE VENTAS POR PERÍODO",
        "periodo": f"Período: {_fecha(total['desde'])} al {_fecha(total['hasta'])}",
        "anterior": (
            f"Período anterior de igual duración: {_fecha(anterior['desde'])} al "
            f"{_fecha(anterior['hasta'])}."
        ),
        "pie": pie,
        "sin_operaciones": datos["sin_operaciones"],
        "recuadros": _recuadros(total, datos["variaciones"], contra),
        # Los gráficos son SVG armados por el sistema, con sus textos ya
        # escapados: la plantilla los inserta tal cual.
        "graficos": graficos,
        "productos": [_fila_de_producto(producto) for producto in datos["productos"]],
        "total_con_descuento": _entero(datos["ventas_con_descuento"]),
        "facturacion_total": _pesos(total["facturacion"]),
        "descuentos_otorgados": _pesos(datos["descuentos_otorgados"]),
        "mayor": _ranking(datos["mayor_facturacion"]),
        "menor": _ranking(datos["menor_facturacion"]),
        "categorias": [
            (
                categoria["nombre"],
                _entero(categoria["items"]),
                _pesos(categoria["facturado"]),
                _porcentaje(categoria["participacion"]),
            )
            for categoria in datos["categorias"]
        ],
        "total_items": _entero(sum(categoria["items"] for categoria in datos["categorias"])),
    }
    if mensual:
        contexto["actual_titulo"] = f"Mes actual — {_nombre_del_mes(total['desde'])}"
        contexto["anterior_titulo"] = f"Mes anterior — {_nombre_del_mes(anterior['desde'])}"
        contexto["actual"] = _comparativo_del_mes(total)
        contexto["mes_anterior"] = _comparativo_del_mes(anterior)
    else:
        contexto["tablas"] = _comparativo_del_periodo(datos["meses"], total)
    return render_to_string("informes/informe.html", contexto)


# ############################################################################
# LOS NÚMEROS
# ############################################################################


def _fecha(dia):
    return dia.strftime("%d/%m/%Y")


def _entero(valor):
    return _con_puntos(int(valor))


def _pesos(valor):
    """Un monto con dos decimales: "$ 13.233.665,53"; los negativos, "−$ 2.884,00"."""
    valor = Decimal(valor)
    signo = "−" if valor < 0 else ""
    return f"{signo}$ {_decimales(abs(valor), 2)}"


def _porcentaje(valor):
    """Un porcentaje con un decimal ("29,9 %"); sin valor, "—"."""
    if valor is None:
        return SIN_DATO
    signo = "−" if valor < 0 else ""
    return f"{signo}{_decimales(abs(Decimal(valor)), 1)} %"


def _variacion(valor, unidad, contra):
    """La variación con su signo ("+17,3 % vs. mes anterior"); sin valor, "—"."""
    if valor is None:
        return f"{SIN_DATO} {contra}"
    valor = Decimal(valor)
    signo = "+" if valor > 0 else ("−" if valor < 0 else "")
    return f"{signo}{_decimales(abs(valor), 1)} {unidad} {contra}"


def _cantidad(valor, por_peso):
    """Por unidades, entera ("1.450"); por peso, con kg y sin ceros sobrantes ("38,75 kg")."""
    if not por_peso:
        return _entero(valor)
    entero, _, fraccion = f"{Decimal(valor):.2f}".partition(".")
    fraccion = fraccion.rstrip("0")
    return _con_puntos(int(entero)) + (f",{fraccion}" if fraccion else "") + " kg"


# ############################################################################
# LAS SECCIONES
# ############################################################################


def _recuadros(total, variaciones, contra):
    return [
        (
            "Facturación total",
            _pesos(total["facturacion"]),
            _variacion(variaciones["facturacion"], "%", contra),
        ),
        (
            "Resultado neto",
            _pesos(total["resultado_neto"]),
            _variacion(variaciones["resultado_neto"], "%", contra),
        ),
        (
            "Margen bruto",
            _porcentaje(total["margen_bruto"]),
            _variacion(variaciones["margen_bruto"], "p.p.", contra),
        ),
        (
            "Ventas exitosas",
            _entero(total["ventas_exitosas"]),
            _variacion(variaciones["ventas_exitosas"], "%", contra),
        ),
    ]


def _comparativo_del_mes(mes):
    """Las filas de la tabla de un mes: ventas y reservas, y los importes de las ventas."""
    return [
        ("Total exitosas", _entero(mes["ventas_exitosas"]), _entero(mes["reservas_exitosas"])),
        ("Total anuladas", _entero(mes["ventas_anuladas"]), _entero(mes["reservas_anuladas"])),
        (
            "Total registradas",
            _entero(mes["ventas_registradas"]),
            _entero(mes["reservas_registradas"]),
        ),
        ("Facturación total", _pesos(mes["facturacion"]), SIN_DATO),
        ("Ganancias totales", _pesos(mes["ganancias"]), SIN_DATO),
        ("Pérdidas por ventas bajo costo", _pesos(mes["perdidas_bajo_costo"]), SIN_DATO),
        ("Pérdidas por anulaciones", _pesos(mes["perdidas_anulaciones"]), SIN_DATO),
        ("Resultado neto", _pesos(mes["resultado_neto"]), SIN_DATO),
        ("Margen bruto", _porcentaje(mes["margen_bruto"]), SIN_DATO),
    ]


def _comparativo_del_periodo(meses, total):
    """
    Las tablas del comparativo del período: de a seis meses; la última, con el
    total del período.
    """
    grupos = [meses[i : i + 6] for i in range(0, len(meses), 6)]
    tablas = []
    for numero, grupo in enumerate(grupos):
        columnas = list(grupo) + ([total] if numero == len(grupos) - 1 else [])
        nombres = [_mes_abreviado(mes["desde"]) for mes in grupo]
        if numero == len(grupos) - 1:
            nombres.append("Total período")

        def fila(nombre, clave, formato, columnas=columnas):
            return (nombre, [formato(columna[clave]) for columna in columnas])

        tablas.append(
            {
                "columnas": nombres,
                "con_total": numero == len(grupos) - 1,
                "grupos": [
                    (
                        "Ventas",
                        [
                            fila("Exitosas", "ventas_exitosas", _entero),
                            fila("Anuladas", "ventas_anuladas", _entero),
                            fila("Registradas", "ventas_registradas", _entero),
                        ],
                    ),
                    (
                        "Reservas",
                        [
                            fila("Exitosas", "reservas_exitosas", _entero),
                            fila("Anuladas", "reservas_anuladas", _entero),
                            fila("Registradas", "reservas_registradas", _entero),
                        ],
                    ),
                    (
                        "Resultados económicos",
                        [
                            fila("Facturación total", "facturacion", _pesos),
                            fila("Ganancias totales", "ganancias", _pesos),
                            fila("Pérdidas por ventas bajo costo", "perdidas_bajo_costo", _pesos),
                            fila("Pérdidas por anulaciones", "perdidas_anulaciones", _pesos),
                            fila("Resultado neto", "resultado_neto", _pesos),
                            fila("Margen bruto", "margen_bruto", _porcentaje),
                        ],
                    ),
                ],
            }
        )
    return tablas


def _fila_de_producto(producto):
    return (
        producto["codigo"],
        producto["nombre"],
        producto["categoria"],
        _cantidad(producto["cantidad"], producto["por_peso"]),
        _entero(producto["ventas_con_descuento"]),
        _porcentaje(producto["descuento_promedio"]),
        _pesos(producto["facturado"]),
    )


def _ranking(productos):
    return [
        (
            f"{puesto}. {producto['nombre']}",
            _cantidad(producto["cantidad"], producto["por_peso"]),
            _pesos(producto["facturado"]),
        )
        for puesto, producto in enumerate(productos, start=1)
    ]
