# Pruebas — Gráficos del informe

| | |
|---|---|
| **Módulo** | Informes estadísticos (gráficos) |
| **Alcance de esta versión** | Paso 3 del plan del módulo (respuesta 693): los gráficos del informe de ventas, en SVG, a partir de los datos del cálculo (paso 2). Cómo se dibujan (D-1070), los gráficos del informe mensual (D-1071) y del informe por período (D-1072), el anillo de categorías (D-1073), los números (D-1074), la escala y los negativos (D-1075), los colores, la letra y las medidas (D-1076), los gráficos sin datos (D-1077), la estructura del SVG (D-1078) y el máximo de meses del informe a pedido (D-1079). |
| **Código de pruebas** | `apps/informes/tests/test_graficos.py` |
| **Documentos relacionados** | [PRUEBAS_informes_calculo.md](PRUEBAS_informes_calculo.md) (los datos del informe), `docs/Informe_Ventas_Modelo.pdf` y `docs/Informe_Ventas_Modelo_Rango.pdf` (los modelos del informe, del autor) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1984 y D-1070 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Los gráficos de cada informe: qué barras, puntos y porciones tienen, su tamaño proporcional al valor, sus textos (números, meses, leyenda, escala), sus colores y los casos especiales (negativos, más de seis categorías, sin datos) (D-1071 a D-1078).
- **Cómo.** Pruebas unitarias de `graficos_del_informe` con datos armados a mano, con la forma que devuelve `datos_del_informe` (D-1067), sin guardar ventas; se lee el SVG generado como XML. Una prueba de integración genera los gráficos desde ventas guardadas en la base y el cálculo real. Las pruebas no miran la imagen: el aspecto lo revisa el autor en un PDF de muestra (respuesta 750) y en el PDF del paso 4.
- **Datos.** Los números de los modelos del autor (octubre de 2026 y mayo a octubre de 2026), y los casos que los modelos no muestran.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1070 | **Cómo se dibujan** (paso 3; respuestas del autor 750 a y 751, 21/11/2026; la función, consultada aparte por no estar documentada). Con código propio, sin librerías nuevas: el SVG se arma como texto y se incrusta en el HTML del PDF (WeasyPrint lo dibuja; verificado el 21/11/2026). `graficos_del_informe(datos)`, en `apps/informes/graficos.py` (nuevo; no es una vista: está al nivel de `servicios.py`). Recibe lo que devuelve `datos_del_informe`. Devuelve un diccionario con el SVG de cada gráfico, como texto: si el período es de un mes (el informe mensual), `operaciones`, `ingresos`, `perdidas` y `categorias`; si es de varios meses, `operaciones`, `facturacion`, `perdidas` y `categorias`. La plantilla del paso 4 pone cada uno en su sección. |
| D-1071 | **Los gráficos del informe mensual** (modelo del autor; respuesta 757). Comparan el mes anterior (D-1061) con el mes del informe; cada uno es una serie, con su nombre en la leyenda: el mes y el año completos (&quot;Septiembre 2026&quot;, &quot;Octubre 2026&quot;). **`operaciones`** (sección &quot;Operaciones: mes actual vs. mes anterior&quot;): seis grupos de barras, &quot;Ventas exitosas&quot;, &quot;Ventas anuladas&quot;, &quot;Ventas registradas&quot;, &quot;Reservas exitosas&quot;, &quot;Reservas anuladas&quot; y &quot;Reservas registradas&quot;, con el eje &quot;Cantidad de operaciones&quot;. **`ingresos`** (título &quot;Ingresos y resultado&quot;): tres grupos, &quot;Facturación total&quot;, &quot;Ganancias totales&quot; y &quot;Resultado neto&quot;. **`perdidas`** (título &quot;Pérdidas (escala propia)&quot;): dos grupos, &quot;Pérdidas por ventas bajo costo&quot; y &quot;Pérdidas por anulaciones&quot;, con su propia escala. En cada grupo, la barra del mes anterior y después la del mes del informe. |
| D-1072 | **Los gráficos del informe por período** (modelo del autor; respuesta 757). Un grupo o un punto por mes, en orden, con el mes abreviado y el año (&quot;May 2026&quot;; los meses: Ene, Feb, Mar, Abr, May, Jun, Jul, Ago, Sep, Oct, Nov, Dic). **`operaciones`** (sección &quot;Evolución de operaciones&quot;): por mes, tres barras: &quot;Ventas exitosas&quot;, &quot;Ventas anuladas&quot; y &quot;Reservas exitosas&quot;, con el eje &quot;Cantidad de operaciones&quot;. **`facturacion`** (sección &quot;Evolución de facturación y resultado neto&quot;): dos líneas con un punto por mes, &quot;Facturación total&quot; y &quot;Resultado neto&quot;. **`perdidas`** (sección &quot;Evolución de pérdidas&quot;): por mes, dos barras: &quot;Pérdidas por ventas bajo costo&quot; y &quot;Pérdidas por anulaciones&quot;. |
| D-1073 | **El anillo de categorías** (respuesta del autor 754 a, 21/11/2026; los dos informes). Una porción por categoría de la facturación por categoría (D-1064), en el mismo orden, con su ángulo proporcional a lo facturado. Con seis categorías o menos, van todas. Con más, las cinco primeras y una porción &quot;Otras&quot;, al final, con lo facturado por el resto; su porcentaje se calcula sobre la suma, con un decimal (D-1060). La leyenda, una línea por porción: el nombre, una raya y el porcentaje (&quot;Electricidad — 29,9 %&quot;, &quot;Otras — 13,0 %&quot;). La tabla del informe sigue con todas las categorías. |
| D-1074 | **Los números** (respuesta del autor 753, 21/11/2026; modelos del autor). Sobre cada barra y cada punto, su valor. **Montos:** de un millón o más (sin el signo), en millones con dos decimales (&quot;$ 13,23 M&quot;); entre mil y un millón, completos sin centavos en el informe mensual (&quot;$ 72.900&quot;) y en miles en el de período (&quot;61 mil&quot;, sin el signo $); de menos de mil, completos sin centavos (&quot;$ 400&quot;; 0 es &quot;$ 0&quot;); los negativos, igual con el signo adelante (&quot;−$ 2,88 M&quot;, &quot;−$ 2.884&quot;). Los redondeos, a la mitad hacia arriba (lejos del 0). Separador de miles, el punto; de decimales, la coma. **Cantidades de operaciones:** el número (&quot;186&quot;). **La escala del eje:** marcas a intervalos redondos (D-1075); el 0 se escribe &quot;0&quot;; los montos de un millón o más, en millones, con un decimal si el intervalo no es de millones enteros (&quot;$ 2,5 M&quot;, &quot;$ 15,0 M&quot;) y sin decimales si lo es (&quot;$ 14 M&quot;); de mil a un millón, en miles (&quot;$ 20 mil&quot;); de menos de mil, completos (&quot;$ 200&quot;). |
| D-1075 | **La escala y los negativos** (respuesta del autor 752 a, 21/11/2026). El intervalo entre marcas es el menor de 1, 2, 2,5 o 5 por una potencia de 10 que sea mayor o igual a la sexta parte de la distancia entre el valor más alto y el más bajo (el más bajo es 0 si no hay negativos); en las cantidades, el intervalo es por lo menos 1. El eje va desde el múltiplo del intervalo igual o menor al valor más bajo hasta el igual o mayor al más alto (con los números del modelo mensual: de 0 a $ 15,0 M de a $ 2,5 M; de 0 a 200 de a 50). Si hay un valor negativo, el eje baja hasta incluirlo y la barra queda por debajo de la línea del 0 (o el punto, en la línea), con su número. Las barras y las distancias de los puntos son proporcionales al valor. Si todos los valores son 0, el eje va de 0 a 5 de a 1 (cantidades) o de 0 a $ 5 mil de a $ 1 mil (montos). El cálculo no cambia: el gráfico dibuja los datos que ya calculó. |
| D-1076 | **Colores, letra y medidas** (respuesta del autor 757, 21/11/2026; modelos del autor). **Colores:** el mes del informe, #1F3A5F (azul oscuro); el mes anterior, #9AA9BB (gris azulado). En el de período: &quot;Ventas exitosas&quot;, &quot;Facturación total&quot; y &quot;Pérdidas por anulaciones&quot;, #1F3A5F; &quot;Ventas anuladas&quot;, &quot;Resultado neto&quot; y &quot;Pérdidas por ventas bajo costo&quot;, #6F93BD (azul medio); &quot;Reservas exitosas&quot;, #B8C4D1 (celeste grisáceo). El anillo, en orden: #1F3A5F, #3D6A99, #6F93BD, #9FB7D1, #C7D4E3 y #8C8C8C (gris; &quot;Otras&quot; es siempre gris). Textos #333333; ejes #999999; líneas de la escala #E5E5E5; línea del 0 #666666. **Letra:** Arial, Helvetica o la sans-serif del sistema. **Medidas** (el SVG se adapta al ancho de la página): los gráficos de una sección entera, 760 × 280; los dos del mensual que van lado a lado (`ingresos` y `perdidas`), 370 × 280; el anillo, 760 × 260. |
| D-1077 | **Los gráficos sin datos** (respuesta del autor 755, 21/11/2026; con D-1065). Si el período no tiene ventas exitosas no hay categorías y no hay anillo: `categorias` es `None` (la plantilla muestra el aviso, paso 4). Las barras y las líneas se dibujan siempre, también con valores en 0 (una barra de alto 0 con su número): un mes sin operaciones, o el mes del informe sin ventas contra un mes anterior con ventas. |
| D-1078 | **La estructura del SVG** (cómo lo leen las pruebas). Cada gráfico es un elemento `svg` con `viewBox` y sin tamaño fijo. Las barras, `rect` con la clase `barra` y el color de su serie; los puntos, `circle` con la clase `punto`; las líneas, `polyline` con la clase `linea`; las porciones del anillo, `path` con la clase `porcion`; la línea del 0, `line` con la clase `cero`. Los textos, `text` con la clase de lo que son: `valor` (el número de una barra o un punto), `grupo` (el nombre de un grupo o de un mes), `eje` (una marca de la escala), `leyenda`, `titulo` (el título dentro del gráfico) y `rotulo` (el nombre del eje). Los textos se escriben escapados (un nombre de categoría con &quot;&amp;&quot; o &quot;&lt;&quot; no rompe el SVG). |
| D-1079 | **El informe a pedido, de 2 a 12 meses** (respuesta del autor 756, 21/11/2026; completa D-1069). Se controla en el formulario del paso 6. Con ese máximo, los gráficos de período tienen hasta 12 grupos o puntos y siempre muestran el número de cada barra y cada punto. Cambio al TF, en la sección 5. |
| D-1080 | **Cómo se prueba** (respuesta del autor 758, 21/11/2026). Pruebas unitarias de `graficos_del_informe` con los datos armados a mano, con la forma de `datos_del_informe`; se lee el SVG como XML y se comparan las barras, puntos y porciones (cantidad, color, alto o ángulo proporcional al valor, debajo de la línea del 0 si es negativo) y los textos de cada clase. Una prueba de integración, con ventas guardadas en la base (como D-1068) y el cálculo real. |

---

## 3. Casos de prueba

### 1. El informe mensual (D-1071, D-1074, D-1075)

#### CP-1984 — El gráfico de operaciones del mensual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1984)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El gráfico de operaciones del mensual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los seis grupos de barras del mes anterior y del mes del informe, sus colores, su alto proporcional, sus números, la leyenda, los grupos y la escala.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1070, D-1071, D-1074, D-1075, D-1076, D-1078; CU-54 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/10/2026 al 31/10/2026 (los del modelo mensual). Octubre: ventas 186 exitosas, 9 anuladas y 195 registradas; reservas 14, 3 y 17. Septiembre (anterior): ventas 171, 12 y 183; reservas 11, 2 y 13.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el de operaciones.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los gráficos son `operaciones`, `ingresos`, `perdidas` y `categorias`. El de operaciones tiene 12 barras: en cada grupo, la de septiembre (#9AA9BB) y la de octubre (#1F3A5F); el alto de cada una es proporcional a su número. Los números, en orden: 171, 186, 12, 9, 183, 195, 11, 14, 2, 3, 13, 17. Los grupos: &quot;Ventas exitosas&quot;, &quot;Ventas anuladas&quot;, &quot;Ventas registradas&quot;, &quot;Reservas exitosas&quot;, &quot;Reservas anuladas&quot; y &quot;Reservas registradas&quot;. La leyenda: &quot;Septiembre 2026&quot; y &quot;Octubre 2026&quot;. La escala: 0, 50, 100, 150 y 200. El nombre del eje: &quot;Cantidad de operaciones&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1985 — Los gráficos de ingresos y de pérdidas del mensual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1985)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los gráficos de ingresos y de pérdidas del mensual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los gráficos de ingresos y resultado y de pérdidas, con los montos en millones y completos, sus escalas y sus títulos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1071, D-1074, D-1075, D-1076, D-1078; CU-54 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/10/2026 al 31/10/2026 (los del modelo mensual). Octubre: facturación 13.233.665,00; ganancias 4.045.167,00; resultado neto 3.935.617,00; pérdidas bajo costo 48.350,00 y por anulaciones 61.200,00. Septiembre: 11.285.394,00; 3.379.520,00; 3.211.220,00; 72.900,00 y 95.400,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el de ingresos.</td></tr><tr><td>2</td><td>Leer el de pérdidas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: título &quot;Ingresos y resultado&quot;; 6 barras, de alto proporcional; los números &quot;$ 11,29 M&quot;, &quot;$ 13,23 M&quot;, &quot;$ 3,38 M&quot;, &quot;$ 4,05 M&quot;, &quot;$ 3,21 M&quot; y &quot;$ 3,94 M&quot;; los grupos &quot;Facturación total&quot;, &quot;Ganancias totales&quot; y &quot;Resultado neto&quot;; la escala 0, &quot;$ 2,5 M&quot;, &quot;$ 5,0 M&quot;, &quot;$ 7,5 M&quot;, &quot;$ 10,0 M&quot;, &quot;$ 12,5 M&quot; y &quot;$ 15,0 M&quot;. Paso 2: título &quot;Pérdidas (escala propia)&quot;; 4 barras, de alto proporcional; los números &quot;$ 72.900&quot;, &quot;$ 48.350&quot;, &quot;$ 95.400&quot; y &quot;$ 61.200&quot;; los grupos &quot;Pérdidas por ventas bajo costo&quot; y &quot;Pérdidas por anulaciones&quot;; la escala 0, &quot;$ 20 mil&quot;, &quot;$ 40 mil&quot;, &quot;$ 60 mil&quot;, &quot;$ 80 mil&quot; y &quot;$ 100 mil&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1986 — Los valores negativos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1986)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los valores negativos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un resultado neto y unas pérdidas por anulaciones negativas queden debajo de la línea del 0, con su número, y que la escala baje hasta incluirlos; también los montos de menos de mil y el 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1074, D-1075, D-1078</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/10/2026 al 31/10/2026 (los de CP-1974 y CP-1976). Octubre: facturación 20.000,00; ganancias 4.000,00; resultado neto −2.884,00; pérdidas bajo costo 300,00 y por anulaciones −400,00. Septiembre: 4.000,00; 800,00; 800,00; 0,00 y 0,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el de ingresos.</td></tr><tr><td>2</td><td>Leer el de pérdidas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los números &quot;$ 4.000&quot;, &quot;$ 20.000&quot;, &quot;$ 800&quot;, &quot;$ 4.000&quot;, &quot;$ 800&quot; y &quot;−$ 2.884&quot;; la barra de octubre del resultado neto empieza en la línea del 0 y va hacia abajo, con su alto proporcional; las otras van hacia arriba; la escala: &quot;−$ 5 mil&quot;, 0, &quot;$ 5 mil&quot;, &quot;$ 10 mil&quot;, &quot;$ 15 mil&quot; y &quot;$ 20 mil&quot;. Paso 2: los números &quot;$ 0&quot;, &quot;$ 300&quot;, &quot;$ 0&quot; y &quot;−$ 400&quot;; la barra de octubre de las anulaciones va hacia abajo desde la línea del 0; las de septiembre tienen alto 0; la escala: &quot;−$ 400&quot;, &quot;−$ 200&quot;, 0, &quot;$ 200&quot; y &quot;$ 400&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. El informe por período (D-1072, D-1074, D-1075)

#### CP-1987 — La evolución de operaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1987)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La evolución de operaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las tres barras de cada mes, sus colores, los meses abreviados, un mes sin operaciones y la escala de cantidades chicas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1070, D-1072, D-1075, D-1076, D-1077, D-1078; CU-55 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/08/2026 al 31/10/2026 (los de CP-1975). Agosto: 2 ventas exitosas, 0 anuladas, 1 reserva exitosa. Septiembre: todo en 0. Octubre: 2, 1 y 0.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el de operaciones.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los gráficos son `operaciones`, `facturacion`, `perdidas` y `categorias`. El de operaciones tiene 9 barras: por mes, &quot;Ventas exitosas&quot; (#1F3A5F), &quot;Ventas anuladas&quot; (#6F93BD) y &quot;Reservas exitosas&quot; (#B8C4D1), de alto proporcional; las de septiembre, de alto 0. Los números, en orden: 2, 0, 1, 0, 0, 0, 2, 1, 0. Los meses: &quot;Ago 2026&quot;, &quot;Sep 2026&quot; y &quot;Oct 2026&quot;. La leyenda: &quot;Ventas exitosas&quot;, &quot;Ventas anuladas&quot; y &quot;Reservas exitosas&quot;. La escala: 0, 1 y 2.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1988 — La evolución de facturación y resultado neto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1988)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La evolución de facturación y resultado neto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las dos líneas con un punto por mes, la altura proporcional de los puntos, sus números, la escala, y un resultado neto negativo debajo de la línea del 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1072, D-1074, D-1075, D-1076, D-1078; CU-55 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/05/2026 al 31/10/2026 (los del modelo por período). Facturación de mayo a octubre: 9.184.560,00; 9.602.315,00; 10.148.730,00; 10.735.480,00; 11.285.394,00; 13.233.665,00. Resultado neto: 2.602.353,00; 2.755.374,00; 2.780.937,00; 3.039.789,00; 3.211.220,00; 3.935.617,00. Paso 2: el resultado neto de julio, −1.500.000,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el de facturación.</td></tr><tr><td>2</td><td>Con el resultado neto de julio negativo, generar los gráficos y leer el de facturación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: dos líneas, &quot;Facturación total&quot; (#1F3A5F) y &quot;Resultado neto&quot; (#6F93BD), cada una con 6 puntos a la altura proporcional a su valor. Los números de la facturación: &quot;$ 9,18 M&quot;, &quot;$ 9,60 M&quot;, &quot;$ 10,15 M&quot;, &quot;$ 10,74 M&quot;, &quot;$ 11,29 M&quot;, &quot;$ 13,23 M&quot;; del resultado neto: &quot;$ 2,60 M&quot;, &quot;$ 2,76 M&quot;, &quot;$ 2,78 M&quot;, &quot;$ 3,04 M&quot;, &quot;$ 3,21 M&quot;, &quot;$ 3,94 M&quot;. Los meses: de &quot;May 2026&quot; a &quot;Oct 2026&quot;. La escala: de 0 a &quot;$ 15,0 M&quot; de a &quot;$ 2,5 M&quot;. Paso 2: el punto de julio del resultado neto queda debajo de la línea del 0, con &quot;−$ 1,50 M&quot;; la escala empieza en &quot;−$ 2,5 M&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1989 — La evolución de pérdidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1989)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La evolución de pérdidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las dos barras de cada mes, los montos en miles, los de menos de mil y de un millón o más, y la escala.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1072, D-1074, D-1075, D-1076, D-1078; CU-55 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/05/2026 al 31/10/2026 (los del modelo por período). Pérdidas bajo costo de mayo a octubre: 61.300,00; 54.800,00; 88.450,00; 69.200,00; 72.900,00; 48.350,00. Por anulaciones: 42.800,00; 38.900,00; 121.600,00; 73.500,00; 95.400,00; 61.200,00. Paso 2: bajo costo de mayo 1.250.000,00 y anulaciones de junio 400,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el de pérdidas.</td></tr><tr><td>2</td><td>Con los cambios del paso 2, generar los gráficos y leer el de pérdidas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 12 barras, por mes &quot;Pérdidas por ventas bajo costo&quot; (#6F93BD) y &quot;Pérdidas por anulaciones&quot; (#1F3A5F), de alto proporcional. Los números, en orden: &quot;61 mil&quot;, &quot;43 mil&quot;, &quot;55 mil&quot;, &quot;39 mil&quot;, &quot;88 mil&quot;, &quot;122 mil&quot;, &quot;69 mil&quot;, &quot;74 mil&quot;, &quot;73 mil&quot;, &quot;95 mil&quot;, &quot;48 mil&quot;, &quot;61 mil&quot;. La escala: de 0 a &quot;$ 125 mil&quot; de a &quot;$ 25 mil&quot;. Paso 2: el de bajo costo de mayo es &quot;$ 1,25 M&quot; y el de anulaciones de junio, &quot;$ 400&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. El anillo de categorías (D-1073)

#### CP-1990 — El anillo con seis categorías

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1990)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El anillo con seis categorías</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica una porción por categoría, en orden, con su color y su ángulo proporcional a lo facturado, la leyenda con el porcentaje, y un nombre con caracteres especiales; también una porción de más de media vuelta y una sola categoría.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1073, D-1076, D-1078; CU-54 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las categorías de un informe del 01/10/2026 al 31/10/2026 (las del modelo mensual, con un nombre cambiado), con la facturación total 13.233.665,00: &quot;Electricidad&quot; 3.959.552,00 (29,9 %); &quot;Pinturas &amp; &lt;Barnices&gt;&quot; 3.203.775,00 (24,2 %); &quot;Plomería&quot; 1.774.698,00 (13,4 %); &quot;Bulonería&quot; 1.581.242,00 (11,9 %); &quot;Herramientas&quot; 1.498.326,00 (11,3 %); &quot;Construcción&quot; 1.216.072,00 (9,2 %). Paso 2: &quot;Herramientas&quot; 70.000,00 (70,0 %) y &quot;Electricidad&quot; 30.000,00 (30,0 %). Paso 3: solo &quot;Herramientas&quot; 50.000,00 (100,0 %) (mutación 3 de informes, respuesta 765).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el anillo.</td></tr><tr><td>2</td><td>Con las categorías del paso 2, generar los gráficos y leer el anillo.</td></tr><tr><td>3</td><td>Con la categoría del paso 3, generar los gráficos y leer el anillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el anillo se lee como XML. Tiene 6 porciones, en el orden de las categorías, con los colores #1F3A5F, #3D6A99, #6F93BD, #9FB7D1, #C7D4E3 y #8C8C8C; el ángulo de cada una es proporcional a lo facturado y entre todas dan la vuelta completa. La leyenda: &quot;Electricidad — 29,9 %&quot;, &quot;Pinturas &amp; &lt;Barnices&gt; — 24,2 %&quot;, &quot;Plomería — 13,4 %&quot;, &quot;Bulonería — 11,9 %&quot;, &quot;Herramientas — 11,3 %&quot; y &quot;Construcción — 9,2 %&quot;. Paso 2: 2 porciones, con los ángulos proporcionales a 70.000,00 y 30.000,00 (la primera, de más de media vuelta), que dan la vuelta completa. Paso 3: 1 porción, que da la vuelta completa; la leyenda: &quot;Herramientas — 100,0 %&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1991 — El anillo con más de seis categorías

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1991)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El anillo con más de seis categorías</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con más de seis categorías vayan las cinco primeras y &quot;Otras&quot;, en gris, con lo facturado por el resto, también con siete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1073, D-1076, D-1078</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las categorías de un informe del 01/10/2026 al 31/10/2026, con la facturación total 100.000,00: &quot;Electricidad&quot; 30.000,00 (30,0 %); &quot;Pinturas&quot; 20.000,00 (20,0 %); &quot;Plomería&quot; 15.000,00 (15,0 %); &quot;Bulonería&quot; 12.000,00 (12,0 %); &quot;Herramientas manuales&quot; 10.000,00 (10,0 %); &quot;Construcción&quot; 6.000,00 (6,0 %); &quot;Jardinería&quot; 4.000,00 (4,0 %); &quot;Adhesivos y selladores&quot; 3.000,00 (3,0 %). Paso 2: sin &quot;Adhesivos y selladores&quot; (siete categorías, total 97.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos y leer el anillo.</td></tr><tr><td>2</td><td>Con siete categorías, generar los gráficos y leer el anillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 6 porciones; la última, &quot;Otras&quot;, en #8C8C8C, con el ángulo de 13.000,00 (lo de Construcción, Jardinería y Adhesivos y selladores). La leyenda: &quot;Electricidad — 30,0 %&quot;, &quot;Pinturas — 20,0 %&quot;, &quot;Plomería — 15,0 %&quot;, &quot;Bulonería — 12,0 %&quot;, &quot;Herramientas manuales — 10,0 %&quot; y &quot;Otras — 13,0 %&quot;. Paso 2: 6 porciones; la última, &quot;Otras&quot;, con lo de Construcción y Jardinería (10.000,00 de 97.000,00): &quot;Otras — 10,3 %&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Sin datos (D-1077)

#### CP-1992 — Los gráficos sin ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1992)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los gráficos sin ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin ventas exitosas no haya anillo y que las barras se dibujen con alto 0 y su número, con la escala de todos en 0 y la de un mes anterior con ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (gráficos del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1075, D-1077; CU-54 y CU-55 (secuencia alternativa)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/10/2026 al 31/10/2026 sin operaciones en octubre ni en septiembre, sin categorías. Paso 2: septiembre con 1 venta exitosa (facturación 1.000,00, ganancias 200,00, resultado neto 200,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar los gráficos.</td></tr><tr><td>2</td><td>Con la venta de septiembre, generar los gráficos y leer el de ingresos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: `categorias` no tiene gráfico. El de operaciones tiene 12 barras de alto 0, con el número 0; su escala: 0, 1, 2, 3, 4 y 5. El de ingresos tiene 6 barras de alto 0, con &quot;$ 0&quot;; su escala: 0, &quot;$ 1 mil&quot;, &quot;$ 2 mil&quot;, &quot;$ 3 mil&quot;, &quot;$ 4 mil&quot; y &quot;$ 5 mil&quot;. Paso 2: las barras de septiembre tienen alto mayor que 0 (&quot;$ 1.000&quot;, &quot;$ 200&quot;, &quot;$ 200&quot;) y las de octubre, alto 0 (&quot;$ 0&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Desde las ventas (D-1070)

#### CP-1993 — Los gráficos desde las ventas registradas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1993)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los gráficos desde las ventas registradas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los gráficos se generen con los datos que calcula el sistema a partir de las ventas guardadas, en un informe mensual y en uno por período.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (gráficos y cálculo del informe con los modelos de ventas e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1067, D-1070, D-1080; CU-54 paso 6, CU-55 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La categoría &quot;Herramientas&quot; con el producto HER0190 &quot;Taladro percutor 650 W&quot;. Ventas de cajero1, guardadas directamente en la base: VTA-00000001, exitosa, del 15/09/2026 (HER0190 1 a 1.000,00, ganancia 200,00); VTA-00000002, exitosa, del 10/10/2026 (HER0190 2 a 1.500,00, total 3.000,00, ganancia 900,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026 y generar sus gráficos.</td></tr><tr><td>2</td><td>Calcular los datos del período del 01/09/2026 al 31/10/2026 y generar sus gráficos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los gráficos son `operaciones`, `ingresos`, `perdidas` y `categorias`, todos SVG válidos; en ingresos, los números &quot;$ 1.000&quot;, &quot;$ 3.000&quot;, &quot;$ 200&quot;, &quot;$ 900&quot;, &quot;$ 200&quot; y &quot;$ 900&quot;; la leyenda del anillo, &quot;Herramientas — 100,0 %&quot;. Paso 2: los gráficos son `operaciones`, `facturacion`, `perdidas` y `categorias`; los meses, &quot;Sep 2026&quot; y &quot;Oct 2026&quot;; en facturación, los números &quot;1 mil&quot; y &quot;3 mil&quot; (facturación, en miles por ser de período) y &quot;$ 200&quot; y &quot;$ 900&quot; (resultado neto, de menos de mil).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| CU-54 paso 6, CU-55 paso 6: los gráficos; la función (D-1070) | CP-1984, CP-1987, CP-1993 |
| Los gráficos del informe mensual (D-1071) | CP-1984, CP-1985, CP-1986 |
| Los gráficos del informe por período (D-1072) | CP-1987, CP-1988, CP-1989 |
| El anillo de categorías (D-1073) | CP-1990, CP-1991 |
| Los números (D-1074) | CP-1984 a CP-1989, CP-1992, CP-1993 |
| La escala y los negativos (D-1075) | CP-1984 a CP-1989, CP-1992 |
| Colores (D-1076) | CP-1984, CP-1987 a CP-1991 |
| Sin datos (D-1077) | CP-1987, CP-1992 |
| La estructura del SVG (D-1078) | CP-1984 a CP-1993 |
| El informe a pedido de 2 a 12 meses (D-1079) | En el formulario (paso 6) |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.12).

| Dónde | Cambio | Decisión |
|---|---|---|
| CU-55 (pasos 2 a 4 y excepción 4) | El informe a pedido abarca de 2 a 12 meses. | D-1069, D-1079 |
