"""
Pruebas del PDF del informe y de su registro (paso 4 de informes) — Gestión
Gama.

Pruebas de integración de InformeVenta.generar con los modelos de ventas,
inventario e informes, y pruebas de html_del_informe con los datos y los
gráficos armados a mano, con la forma de datos_del_informe y
graficos_del_informe. El texto del PDF no se lee (no está instalado pypdf): se
verifica que sea un PDF y se cuentan sus páginas; los textos se leen del HTML
(D-1089).

Fuentes: CU-54, CU-55, RF-16 y las decisiones del autor D-1081 a D-1089
(docs/Informes/pruebas/PRUEBAS_informes_pdf.md), con los modelos del autor
(docs/Informe_Ventas_Modelo.pdf y docs/Informe_Ventas_Modelo_Rango.pdf).
"""

import html as html_lib
import re
import zlib
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from freezegun import freeze_time

from apps.informes.models import InformeVenReserva, InformeVenta, InformeVenVenta
from apps.informes.pdf import html_del_informe

from .conftest import guardar_informe
from .test_calculo import alta, categoria, con_renglones, en, reservar, vender  # noqa: F401
from .test_graficos import mes

OCTUBRE = (date(2026, 10, 1), date(2026, 10, 31))

# ############################################################################
# LA LECTURA DEL PDF Y DEL HTML
# ############################################################################


def paginas(contenido):
    """Las páginas de un PDF: los objetos de tipo Page, también los comprimidos."""
    partes = [contenido]
    for flujo in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", contenido, re.S):
        try:
            partes.append(zlib.decompress(flujo.group(1)))
        except zlib.error:
            continue
    return len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", b"".join(partes)))


def texto(fragmento):
    """El texto de un fragmento de HTML, sin etiquetas, con los espacios simples."""
    sin_estilos = re.sub(r"<style.*?</style>", " ", fragmento, flags=re.S)
    sin_etiquetas = re.sub(r"<[^>]+>", " ", sin_estilos)
    return re.sub(r"\s+", " ", html_lib.unescape(sin_etiquetas)).strip()


def tablas(contenido):
    """Cada tabla, como una lista de filas; cada fila, el texto de sus celdas."""
    return [
        [
            [texto(celda) for celda in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", fila, re.S)]
            for fila in re.findall(r"<tr[^>]*>(.*?)</tr>", tabla, re.S)
        ]
        for tabla in re.findall(r"<table[^>]*>(.*?)</table>", contenido, re.S)
    ]


def tabla_con(contenido, celda):
    """La única tabla que tiene la celda indicada."""
    [encontrada] = [t for t in tablas(contenido) if any(celda in fila for fila in t)]
    return encontrada


def fila(tabla, primera):
    """La fila que empieza con la celda indicada."""
    [encontrada] = [f for f in tabla if f and f[0] == primera]
    return encontrada


def en_orden(contenido, *frases):
    """Las frases aparecen en el texto, en ese orden."""
    completo = texto(contenido)
    posiciones = [completo.index(frase) for frase in frases]
    assert posiciones == sorted(posiciones)


# ############################################################################
# LOS DATOS Y LOS GRÁFICOS, CON LA FORMA DEL CÁLCULO (D-1067, D-1070)
# ############################################################################


def graficos(*claves):
    return {clave: f'<svg class="grafico" id="g-{clave}"></svg>' for clave in claves}


MENSUALES = graficos("operaciones", "ingresos", "perdidas", "categorias")
DE_PERIODO = graficos("operaciones", "facturacion", "perdidas", "categorias")


def datos_del_informe_de_prueba(meses, total, anterior, variaciones, **resto):
    datos = {
        "meses": meses,
        "total": total,
        "anterior": anterior,
        "variaciones": variaciones,
        "productos": [],
        "ventas_con_descuento": 0,
        "descuentos_otorgados": Decimal("0.00"),
        "mayor_facturacion": [],
        "menor_facturacion": [],
        "categorias": [],
        "sin_operaciones": False,
        "ventas": [],
        "reservas": [],
    }
    datos.update(resto)
    return datos


def variaciones(facturacion, neto, margen, exitosas):
    def valor(v):
        return None if v is None else Decimal(v)

    return {
        "facturacion": valor(facturacion),
        "resultado_neto": valor(neto),
        "margen_bruto": valor(margen),
        "ventas_exitosas": valor(exitosas),
    }


OCTUBRE_MODELO = dict(
    ventas_exitosas=186,
    ventas_anuladas=9,
    ventas_registradas=195,
    reservas_exitosas=14,
    reservas_anuladas=3,
    reservas_registradas=17,
    facturacion="13233665.53",
    ganancias="4045167.00",
    perdidas_bajo_costo="48350.00",
    perdidas_anulaciones="61200.00",
    resultado_neto="3935617.00",
    margen_bruto="30.2",
)
SEPTIEMBRE_MODELO = dict(
    ventas_exitosas=171,
    ventas_anuladas=12,
    ventas_registradas=183,
    reservas_exitosas=11,
    reservas_anuladas=2,
    reservas_registradas=13,
    facturacion="11285394.00",
    ganancias="3379520.00",
    perdidas_bajo_costo="72900.00",
    perdidas_anulaciones="95400.00",
    resultado_neto="3211220.00",
    margen_bruto="29.3",
)


def mensual(cambios=None, **resto):
    octubre = mes(2026, 10, **dict(OCTUBRE_MODELO, **(cambios or {})))
    return datos_del_informe_de_prueba(
        [octubre],
        octubre,
        mes(2026, 9, **SEPTIEMBRE_MODELO),
        resto.pop("variaciones", variaciones("17.3", "22.6", "0.9", "8.8")),
        **resto,
    )


FACTURACION = ("9184560", "9602315", "10148730", "10735480", "11285394", "13233665")


def de_periodo(ultimo_mes=10):
    meses = [
        mes(2026, numero, facturacion=f"{FACTURACION[numero - 5]}.00", margen_bruto="29.0")
        for numero in range(5, min(ultimo_mes, 10) + 1)
    ]
    meses += [
        mes(2026, numero, facturacion="1000.00", margen_bruto="20.0")
        for numero in range(11, ultimo_mes + 1)
    ]
    total = mes(2026, 5, facturacion="64190144.00", margen_bruto="29.2")
    total["hasta"] = meses[-1]["hasta"]
    anterior = mes(2025, 11)
    anterior["hasta"] = date(2026, 4, 30)
    return datos_del_informe_de_prueba(
        meses, total, anterior, variaciones("26.8", "27.4", "0.8", "14.8")
    )


def producto(codigo, nombre, categoria_, cantidad, con_descuento, promedio, facturado, peso=False):
    return {
        "codigo": codigo,
        "nombre": nombre,
        "categoria": categoria_,
        "cantidad": Decimal(cantidad),
        "por_peso": peso,
        "ventas_con_descuento": con_descuento,
        "descuento_promedio": None if promedio is None else Decimal(promedio),
        "facturado": Decimal(facturado),
    }


def html_mensual(datos, graficos_=MENSUALES, usuario=None):
    return html_del_informe(datos, graficos_, "INF-00000001", en(1, 11, 0, 5), usuario)


# ############################################################################
# 1. GENERAR EL INFORME — D-1086, D-1087
# ############################################################################


@pytest.fixture
def ventas_de_octubre(vender, alta, reservar):  # noqa: F811
    """Las ventas de septiembre y octubre de 2026 de CP-1994, con su reserva."""
    taladro = alta("Taladro percutor 650 W", "HER0190", categoria("Herramientas"))
    con_renglones(vender, 1, en(15, 9), [(taladro, "1", "1000.00")], ganancia="200.00")
    con_renglones(vender, 2, en(10, 10), [(taladro, "2", "1500.00")], ganancia="900.00")
    con_renglones(vender, 3, en(12, 10), [(taladro, "1", "1500.00")], anulada=en(13, 10))
    reservar(1, en(19, 10), "Confirmada", en(20, 10))


def codigos(informe):
    return (
        [v.venta.cod_venta for v in informe.ventas.order_by("venta__cod_venta")],
        [r.reserva.cod_reserva for r in informe.reservas.order_by("reserva__cod_reserva")],
    )


@pytest.mark.django_db
class TestGenerarElInforme:
    def test_generar_el_informe_mensual_automatico(self, ventas_de_octubre, archivos_temporales):
        """[CP-1994]"""
        with freeze_time(en(1, 11, 0, 5)):
            informe = InformeVenta.generar(*OCTUBRE)

        informe = InformeVenta.objects.get(pk=informe.pk)
        assert (
            informe.cod_informe,
            informe.usuario,
            informe.es_automatico,
            informe.fecha_hora_creacion,
            informe.periodo_desde,
            informe.periodo_hasta,
            informe.archivo.name,
        ) == ("INF-00000001", None, True, en(1, 11, 0, 5), *OCTUBRE, "informes/INF-00000001.pdf")
        contenido = (archivos_temporales / "informes" / "INF-00000001.pdf").read_bytes()
        assert contenido.startswith(b"%PDF")
        assert paginas(contenido) == 3
        assert codigos(informe) == (["VTA-00000002", "VTA-00000003"], ["RVA-00000001"])

    def test_generar_el_informe_por_periodo_a_pedido(
        self, vender, alta, gerente, archivos_temporales  # noqa: F811
    ):
        """[CP-1995]"""
        taladro = alta("Taladro percutor 650 W", "HER0190", categoria("Herramientas"))
        con_renglones(vender, 1, en(15, 9), [(taladro, "1", "1000.00")], ganancia="200.00")
        con_renglones(vender, 2, en(10, 10), [(taladro, "2", "1500.00")], ganancia="900.00")
        con_renglones(vender, 3, en(12, 10), [(taladro, "1", "1500.00")], anulada=en(13, 10))
        guardar_informe(7, periodo_desde=date(2026, 8, 1), periodo_hasta=date(2026, 8, 31))
        periodo = (date(2026, 9, 1), date(2026, 10, 31))

        with freeze_time(en(20, 11, 22, 5)):
            informe = InformeVenta.generar(*periodo, gerente)
        informe = InformeVenta.objects.get(pk=informe.pk)
        assert (
            informe.cod_informe,
            informe.usuario,
            informe.es_automatico,
            informe.fecha_hora_creacion,
            informe.periodo_desde,
            informe.periodo_hasta,
            informe.archivo.name,
        ) == (
            "INF-00000008",
            gerente,
            False,
            en(20, 11, 22, 5),
            *periodo,
            "informes/INF-00000008.pdf",
        )
        contenido = (archivos_temporales / "informes" / "INF-00000008.pdf").read_bytes()
        assert contenido.startswith(b"%PDF")
        assert paginas(contenido) == 4
        assert codigos(informe) == (["VTA-00000001", "VTA-00000002", "VTA-00000003"], [])

        with freeze_time(en(20, 11, 22, 10)):
            otro = InformeVenta.generar(*periodo, gerente)
        assert (otro.cod_informe, otro.archivo.name) == (
            "INF-00000009",
            "informes/INF-00000009.pdf",
        )
        assert (archivos_temporales / "informes" / "INF-00000009.pdf").exists()
        assert InformeVenta.objects.filter(periodo_desde=periodo[0]).count() == 2

    def test_si_el_pdf_falla_no_se_guarda_nada(self, ventas_de_octubre, archivos_temporales):
        """[CP-1996]"""
        with (
            patch("weasyprint.HTML.write_pdf", side_effect=RuntimeError("falla el PDF")),
            pytest.raises(RuntimeError),
        ):
            InformeVenta.generar(*OCTUBRE)

        assert InformeVenta.objects.count() == 0
        assert (InformeVenVenta.objects.count(), InformeVenReserva.objects.count()) == (0, 0)
        carpeta = archivos_temporales / "informes"
        assert not carpeta.exists() or not any(carpeta.iterdir())


# ############################################################################
# 2. EL HTML DEL INFORME — D-1081 a D-1085, D-1088
# ############################################################################


class TestElHtmlDelInforme:
    def test_el_encabezado_y_el_pie_del_mensual(self):
        """[CP-1997]"""
        contenido = html_mensual(mensual())
        assert re.search(r'<img[^>]+src="[^"]*icono_gestiongama_1024\.png"', contenido)
        completo = texto(contenido)
        for frase in (
            "GAMA FERRETERÍA",
            "Dirección del local · CUIT 00-00000000-0 · Tel. (0000) 000-0000",
            "INFORME MENSUAL DE VENTAS",
            "Período: 01/10/2026 al 31/10/2026",
            "Generado por GestionGama+ · 01/11/2026 00:05 · Generación automática",
        ):
            assert frase in completo
        assert "Usuario" not in completo
        assert "counter(page)" in contenido
        assert "counter(pages)" in contenido

    @pytest.mark.django_db
    def test_el_encabezado_y_el_pie_del_de_periodo(self, gerente):
        """[CP-1998]"""
        contenido = html_del_informe(
            de_periodo(), DE_PERIODO, "INF-00000002", en(20, 11, 22, 5), gerente
        )
        completo = texto(contenido)
        for frase in (
            "INFORME DE VENTAS POR PERÍODO",
            "Período: 01/05/2026 al 31/10/2026",
            "Período anterior de igual duración: 01/11/2025 al 30/04/2026.",
            "Generado por GestionGama+ · Solicitud manual · 20/11/2026 22:05 · "
            "Usuario: Gabriela Gómez",
        ):
            assert frase in completo
        assert "INFORME MENSUAL DE VENTAS" not in completo

    def test_el_resumen_y_el_comparativo_del_mensual(self):
        """[CP-1999]"""
        contenido = html_mensual(mensual())
        completo = texto(contenido)
        for recuadro in (
            "Facturación total $ 13.233.665,53 +17,3 % vs. mes anterior",
            "Resultado neto $ 3.935.617,00 +22,6 % vs. mes anterior",
            "Margen bruto 30,2 % +0,9 p.p. vs. mes anterior",
            "Ventas exitosas 186 +8,8 % vs. mes anterior",
        ):
            assert recuadro in completo

        actual = tabla_con(contenido, "Mes actual — Octubre 2026")
        assert fila(actual, "Total exitosas") == ["Total exitosas", "186", "14"]
        assert fila(actual, "Total anuladas") == ["Total anuladas", "9", "3"]
        assert fila(actual, "Total registradas") == ["Total registradas", "195", "17"]
        assert fila(actual, "Facturación total") == ["Facturación total", "$ 13.233.665,53", "—"]
        assert fila(actual, "Ganancias totales") == ["Ganancias totales", "$ 4.045.167,00", "—"]
        assert fila(actual, "Pérdidas por ventas bajo costo") == [
            "Pérdidas por ventas bajo costo",
            "$ 48.350,00",
            "—",
        ]
        assert fila(actual, "Pérdidas por anulaciones") == [
            "Pérdidas por anulaciones",
            "$ 61.200,00",
            "—",
        ]
        assert fila(actual, "Resultado neto") == ["Resultado neto", "$ 3.935.617,00", "—"]
        assert fila(actual, "Margen bruto") == ["Margen bruto", "30,2 %", "—"]
        anterior = tabla_con(contenido, "Mes anterior — Septiembre 2026")
        assert fila(anterior, "Facturación total") == ["Facturación total", "$ 11.285.394,00", "—"]
        assert "Montos en pesos argentinos (ARS)." in completo

        en_orden(
            contenido,
            "1. Resumen del período",
            "2. Comparativo mensual",
            "3. Operaciones: mes actual vs. mes anterior",
            "4. Valores monetarios: mes actual vs. mes anterior",
            "5. Productos vendidos en el mes",
            "6. Ranking de productos (por facturación)",
            "7. Facturación por categoría",
        )
        for clave in ("operaciones", "ingresos", "perdidas"):
            assert f'id="g-{clave}"' in contenido

        contenido = html_mensual(mensual(variaciones=variaciones("-12.5", "0.0", None, None)))
        completo = texto(contenido)
        assert "−12,5 % vs. mes anterior" in completo
        assert "0,0 % vs. mes anterior" in completo
        assert completo.count("— vs. mes anterior") == 2

    def test_el_comparativo_del_de_periodo(self):
        """[CP-2000]"""
        contenido = html_del_informe(
            de_periodo(), DE_PERIODO, "INF-00000002", en(20, 11, 22, 5), None
        )
        meses = ["May 2026", "Jun 2026", "Jul 2026", "Ago 2026", "Sep 2026", "Oct 2026"]
        comparativo = tabla_con(contenido, "May 2026")
        assert comparativo[0] == ["", *meses, "Total período"]
        for grupo in ("Ventas", "Reservas", "Resultados económicos"):
            assert [grupo] in comparativo
        facturacion = fila(comparativo, "Facturación total")
        assert (facturacion[1], facturacion[-1]) == ("$ 9.184.560,00", "$ 64.190.144,00")
        assert fila(comparativo, "Margen bruto")[-1] == "29,2 %"
        for nombre in ("Exitosas", "Anuladas", "Registradas"):
            assert sum(1 for f in comparativo if f and f[0] == nombre) == 2
        assert (
            "Montos en pesos argentinos (ARS). El margen bruto del total se calcula sobre los "
            "totales del período." in texto(contenido)
        )
        assert "Facturación total $ 64.190.144,00 +26,8 % vs. período anterior" in texto(contenido)
        en_orden(
            contenido,
            "1. Resumen del período",
            "2. Comparativo mensual",
            "3. Evolución de operaciones",
            "4. Evolución de facturación y resultado neto",
            "5. Evolución de pérdidas",
            "6. Productos vendidos en el período",
            "7. Ranking de productos (por facturación)",
            "8. Facturación por categoría",
        )
        for clave in ("operaciones", "facturacion", "perdidas"):
            assert f'id="g-{clave}"' in contenido

        contenido = html_del_informe(
            de_periodo(12), DE_PERIODO, "INF-00000002", en(20, 11, 22, 5), None
        )
        primera = tabla_con(contenido, "May 2026")
        segunda = tabla_con(contenido, "Nov 2026")
        assert primera[0] == ["", *meses]
        assert segunda[0] == ["", "Nov 2026", "Dic 2026", "Total período"]

    def test_los_productos_el_ranking_y_las_categorias(self):
        """[CP-2001]"""
        productos = [
            producto(
                "ELE0112",
                "Cable unipolar 2,5 mm (rollo 100 m)",
                "Electricidad",
                "38",
                6,
                "8.0",
                "2537240.00",
            ),
            producto(
                "CLA0002G",
                'Clavo espiralado Galvanizado 2" - a granel',
                "Clavos y grapas",
                "38.75",
                2,
                "5.0",
                "152600.00",
                peso=True,
            ),
            producto(
                "BUL0010S",
                'Tornillo autoperf. 8x1" (caja x100) - a granel',
                "Bulonería",
                "1450",
                0,
                None,
                "108750.00",
            ),
            producto("HER0300", "Pinza & <corte>", "Herramientas", "3", 0, None, "45000.50"),
        ]
        categorias_ = [
            {"nombre": n, "items": i, "facturado": Decimal(f), "participacion": Decimal(p)}
            for n, i, f, p in (
                ("Electricidad", 6, "2537240.00", "89.2"),
                ("Clavos y grapas", 2, "152600.00", "5.4"),
                ("Bulonería", 10, "108750.00", "3.8"),
                ("Herramientas", 3, "45000.50", "1.6"),
            )
        ]
        datos = mensual(
            {"facturacion": "2843590.50"},
            productos=productos,
            ventas_con_descuento=8,
            descuentos_otorgados=Decimal("305160.00"),
            mayor_facturacion=productos,
            categorias=categorias_,
        )
        contenido = html_mensual(datos)

        vendidos = tabla_con(contenido, "Ventas c/ descuento")
        assert vendidos[0] == [
            "Código",
            "Producto",
            "Categoría",
            "Cantidad",
            "Ventas c/ descuento",
            "Desc. prom.",
            "Facturado",
        ]
        assert fila(vendidos, "ELE0112") == [
            "ELE0112",
            "Cable unipolar 2,5 mm (rollo 100 m)",
            "Electricidad",
            "38",
            "6",
            "8,0 %",
            "$ 2.537.240,00",
        ]
        assert fila(vendidos, "BUL0010S")[3:] == ["1.450", "0", "—", "$ 108.750,00"]
        assert fila(vendidos, "CLA0002G")[3:] == ["38,75 kg", "2", "5,0 %", "$ 152.600,00"]
        assert fila(vendidos, "HER0300")[1:] == [
            "Pinza & <corte>",
            "Herramientas",
            "3",
            "0",
            "—",
            "$ 45.000,50",
        ]
        assert "Pinza &amp; &lt;corte&gt;" in contenido
        assert fila(vendidos, "") == ["", "TOTAL", "", "", "8", "", "$ 2.843.590,50"]
        assert (
            "Ordenado por facturación. Cantidades en unidades, salvo que se indique otra unidad "
            "de medida. Descuentos otorgados en el período: $ 305.160,00." in texto(contenido)
        )

        mayor = tabla_con(contenido, "5 productos con mayor facturación")
        assert fila(mayor, "1. Cable unipolar 2,5 mm (rollo 100 m)") == [
            "1. Cable unipolar 2,5 mm (rollo 100 m)",
            "38",
            "$ 2.537.240,00",
        ]
        assert fila(mayor, "4. Pinza & <corte>") == ["4. Pinza & <corte>", "3", "$ 45.000,50"]
        menor = tabla_con(contenido, "5 productos con menor facturación")
        assert ["No hay otros productos vendidos en el período."] in menor

        categorias_tabla = tabla_con(contenido, "Ítems vendidos")
        assert categorias_tabla[0] == ["Categoría", "Ítems vendidos", "Facturado", "Participación"]
        assert fila(categorias_tabla, "Electricidad") == [
            "Electricidad",
            "6",
            "$ 2.537.240,00",
            "89,2 %",
        ]
        assert fila(categorias_tabla, "TOTAL") == ["TOTAL", "21", "$ 2.843.590,50", "100,0 %"]
        assert 'id="g-categorias"' in contenido

    def test_los_avisos_sin_operaciones_y_sin_ventas(self):
        """[CP-2002]"""
        vacio = dict.fromkeys(OCTUBRE_MODELO, 0)
        vacio.update(
            {clave: "0.00" for clave in OCTUBRE_MODELO if isinstance(OCTUBRE_MODELO[clave], str)}
        )
        vacio["margen_bruto"] = None
        sin_ventas = graficos("operaciones", "ingresos", "perdidas")
        sin_ventas["categorias"] = None

        datos = mensual(
            vacio,
            variaciones=variaciones("-100.0", "-100.0", None, "-100.0"),
            sin_operaciones=True,
        )
        contenido = html_mensual(datos, sin_ventas)
        completo = texto(contenido)
        assert "No se registraron operaciones en el período." in completo
        assert completo.count("No se registraron ventas en el período.") == 3
        assert "Facturación total $ 0,00" in completo
        assert "Margen bruto —" in completo
        assert not [t for t in tablas(contenido) if any("Ventas c/ descuento" in f for f in t)]
        assert not [t for t in tablas(contenido) if any("Ítems vendidos" in f for f in t)]

        con_anulada = dict(vacio, ventas_anuladas=1, ventas_registradas=1)
        con_anulada.update(perdidas_anulaciones="3000.00", resultado_neto="-3000.00")
        contenido = html_mensual(mensual(con_anulada), sin_ventas)
        completo = texto(contenido)
        assert "No se registraron operaciones en el período." not in completo
        assert completo.count("No se registraron ventas en el período.") == 3
        assert "$ 3.000,00" in completo
        assert "Resultado neto −$ 3.000,00" in completo
