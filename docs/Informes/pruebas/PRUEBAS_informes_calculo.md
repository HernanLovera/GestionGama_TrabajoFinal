# Pruebas — Cálculo de los datos del informe

| | |
|---|---|
| **Módulo** | Informes estadísticos (cálculo de los datos) |
| **Alcance de esta versión** | Paso 2 del plan del módulo (respuesta 693): el cálculo de los datos del informe de ventas, sin el PDF. Qué cuenta en cada mes (D-1059), los importes (D-1060), el período anterior y las variaciones (D-1061), los productos vendidos (D-1062), el ranking (D-1063), la facturación por categoría (D-1064), el período sin operaciones (D-1065), lo que se vincula al informe (D-1066) y la función que lo calcula (D-1067). |
| **Código de pruebas** | `apps/informes/tests/test_calculo.py` y `apps/informes/tests/conftest.py` |
| **Documentos relacionados** | [PRUEBAS_informes_modelos.md](PRUEBAS_informes_modelos.md) (el modelo del informe), [PRUEBAS_ventas_modelos.md](../../Ventas/pruebas/PRUEBAS_ventas_modelos.md) (las ventas, las reservas y el historial de descuentos; D-1052 a D-1054), `docs/Informe_Ventas_Modelo.pdf` y `docs/Informe_Ventas_Modelo_Rango.pdf` (los modelos del informe, del autor) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1972 y D-1059 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Los datos que devuelve el cálculo para un período: cada mes y el total (D-1059, D-1060), el período anterior y las variaciones (D-1061), los productos (D-1062), el ranking (D-1063), las categorías (D-1064), el período sin operaciones (D-1065) y las ventas y reservas que se vinculan (D-1066).
- **Cómo.** Pruebas de integración de `datos_del_informe` con los modelos de ventas, descuentos e inventario, sobre la base de prueba (D-1068). Las ventas, sus renglones, el historial de descuentos y las reservas se guardan directamente en la base, con sus datos ya válidos y con fechas fijas: el cálculo solo los lee.
- **Datos.** Artículos de ferretería; ventas de cajero1 y reservas de Juan Pérez, de 2026. Las fechas y horas son de Argentina.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1059 | **Qué cuenta en cada mes** (paso 2; respuestas del autor 706 a, 707, 708, 734 y 735 a, 20/11 y 21/11/2026; con D-1052 a D-1054). El cálculo se hace mes por mes, con los meses en hora de Argentina (del día 1 a las 00:00 al último día a las 23:59:59). **Ventas exitosas del mes:** las hechas en el mes (por su fecha y hora), salvo las anuladas en ese mismo mes; una venta anulada en un mes posterior cuenta como exitosa en el mes en que se hizo. **Ventas anuladas del mes:** las anuladas en el mes (por su fecha y hora de anulación), aunque se hayan hecho antes. Una venta hecha y anulada en el mismo mes cuenta una sola vez, como anulada. **Reservas:** por su fecha y hora de finalización; una confirmada cuenta como exitosa y una anulada como anulada; las pendientes no cuentan. **Registradas** (ventas y reservas): exitosas + anuladas del mes. En un período de varios meses, cada dato del total es la suma de los meses (735 a). |
| D-1060 | **Los importes** (respuestas del autor 706 a, 709, 735 a y 744 a, 20/11 y 21/11/2026). De cada mes: **facturación total** = Σ precio total de las ventas exitosas del mes; **ganancias totales** = Σ ganancia de las exitosas; **pérdidas por ventas bajo costo** = Σ pérdida de las exitosas; **pérdidas por anulaciones** = Σ pérdida por anulación de las anuladas del mes y, por cada anulada que se hizo en un mes anterior, además su ganancia − su pérdida (lo que esa venta había sumado en su mes; así los meses suman lo que realmente pasó). Una devolución de una venta bajo costo de un mes anterior resta (0 + 0 − pérdida), y la línea del mes puede quedar negativa (744 a). **Resultado neto** = ganancias − pérdidas bajo costo − pérdidas por anulaciones. **Margen bruto** = (ganancias − pérdidas bajo costo) / facturación × 100; sin facturación, no hay margen. El total de un período de varios meses suma los importes de los meses; su margen se calcula sobre esos totales, no se suma. Los importes, en pesos con dos decimales; los porcentajes, con un decimal, redondeados a la mitad hacia arriba (lejos del 0: 12,25 → 12,3; −34,375 → −34,4). |
| D-1061 | **El período anterior y las variaciones** (respuestas del autor 710 a y 720 b, 21/11/2026). El período anterior tiene la misma cantidad de meses y termina el día antes del comienzo del período (del mensual de octubre de 2026, septiembre de 2026; del de mayo a octubre de 2026, de noviembre de 2025 a abril de 2026). Sus datos se calculan con las mismas reglas (D-1059, D-1060), al generar el informe. **Variaciones** del total contra el anterior: facturación total, resultado neto y ventas exitosas, en porcentaje: (actual − anterior) / el anterior sin su signo × 100 (con el resultado neto anterior negativo, una mejora da un porcentaje positivo); margen bruto, en puntos porcentuales: actual − anterior. Si el anterior es 0, o si alguno de los dos no tiene margen, la variación no se puede calcular (en el informe, &quot;—&quot;). |
| D-1062 | **Los productos vendidos** (respuestas del autor 711, 712, 713 a, 737, 740, 741 a, 742 a y 743 a, 21/11/2026; modelos del autor del 21/11/2026). Salen solo de los renglones de las ventas exitosas del período. Una fila por producto: el empaquetado y el fraccionado son productos distintos, cada uno en su fila. **Código:** el del producto (no cambia). **Nombre:** el copiado en el renglón de la última venta del período (743 a). **Categoría:** la de primer nivel de la categoría que el producto tiene al generar el informe (&quot;Herramientas &gt; Manuales &gt; Destornilladores&quot; → &quot;Herramientas&quot;). **Cantidad:** la suma de las cantidades; si el producto se mide por peso, en kg (el informe lo muestra con su unidad, paso 4). **Ventas c/ descuento:** las entradas del historial de descuentos de ese producto en las ventas exitosas del período (un renglón con descuento, una entrada: un producto que aparece dos veces en una venta con dos descuentos cuenta 2). **Desc. prom.:** el porcentaje promedio de esas entradas, ponderado por su cantidad; solo las unidades vendidas con descuento; sin descuentos, no hay promedio (en el informe, &quot;—&quot;). **Facturado:** la suma del precio total de sus renglones. Orden: por facturado, de mayor a menor; si empatan, por nombre. **Total de &quot;Ventas c/ descuento&quot;:** la suma de la columna (cuántas veces se aplicó un descuento en el período). **Descuentos otorgados en el período:** Σ monto del descuento de los renglones de las ventas exitosas (el historial no guarda el monto). |
| D-1063 | **El ranking** (respuestas del autor 715 b y 738, 21/11/2026; modelos del autor del 21/11/2026). Por facturado, con todos los productos vendidos en el período (también los fraccionados y los medidos por peso; la cantidad es informativa). **5 con mayor facturación:** los cinco primeros de mayor a menor; si empatan, por nombre. **5 con menor facturación:** de menor a mayor, si empatan por nombre, hasta cinco, sin los que ya están en la otra lista: con 7 productos vendidos tiene 2; con 5 o menos queda vacía. Un producto sin ventas en el período no entra. |
| D-1064 | **La facturación por categoría** (respuestas del autor 716 a y 739 a, 21/11/2026; modelos del autor del 21/11/2026). Una fila por categoría de primer nivel (D-1062), con los productos vendidos en el período. **Ítems vendidos:** cuántas veces apareció un producto de esa categoría en una venta exitosa: cada producto cuenta una vez por venta (dos renglones del mismo producto en una venta, por ejemplo de dos lotes, cuentan 1; una caja de tornillos y tornillos sueltos en una venta cuentan 2). **Facturado:** la suma del precio total de sus renglones. **Participación:** facturado / facturación total × 100, con un decimal. Orden: por facturado, de mayor a menor; si empatan, por nombre. |
| D-1065 | **Un período sin operaciones** (CU-54 y CU-55, secuencia alternativa; respuesta del autor 719, 21/11/2026). Un mes no tiene operaciones si no tiene ventas exitosas, ni anuladas, ni reservas confirmadas o anuladas (D-1059). Su columna queda en 0 y sin margen. El período no tiene operaciones si ninguno de sus meses las tiene: los datos lo indican, y el informe muestra el aviso (paso 4). Sin ventas exitosas no hay productos, ranking ni categorías, aunque haya otras operaciones. Las variaciones siguen D-1061 (con el anterior en 0, no se calculan). |
| D-1066 | **Lo que se vincula al informe** (respuesta del autor 720 b, 21/11/2026; completa D-1047). Las ventas que cuentan en el período (exitosas y anuladas de sus meses; cada una una sola vez, aunque cuente en dos meses del período) y las reservas que cuentan (confirmadas y anuladas). No se vinculan las del período anterior: se leen por su fecha para comparar. El cálculo las devuelve; las vincula quien guarda el informe (paso 4). |
| D-1067 | **La función del cálculo** (respuestas del autor 721, 21/11/2026; consultada aparte por no estar documentada). `datos_del_informe(desde, hasta)`, en `apps/informes/servicios.py` (nuevo). Recibe el primer día del primer mes y el último día del último mes (el formulario del informe a pedido convierte el MM/AAAA, paso 6; la tarea del informe automático calcula el mes pasado, paso 5). No guarda nada. Devuelve un diccionario: `meses` (lista, un diccionario por mes, en orden), `total` y `anterior` (un diccionario cada uno, con las mismas claves), `variaciones`, `productos`, `ventas_con_descuento`, `descuentos_otorgados`, `mayor_facturacion`, `menor_facturacion`, `categorias`, `sin_operaciones`, `ventas` y `reservas`. Cada mes, el total y el anterior: `desde`, `hasta`, `ventas_exitosas`, `ventas_anuladas`, `ventas_registradas`, `reservas_exitosas`, `reservas_anuladas`, `reservas_registradas`, `facturacion`, `ganancias`, `perdidas_bajo_costo`, `perdidas_anulaciones`, `resultado_neto` y `margen_bruto` (`None` sin margen). `variaciones`: `facturacion`, `resultado_neto`, `margen_bruto` y `ventas_exitosas` (`None` si no se puede calcular). Cada producto: `codigo`, `nombre`, `categoria`, `cantidad`, `por_peso`, `ventas_con_descuento`, `descuento_promedio` (`None` sin descuentos) y `facturado`; `mayor_facturacion` y `menor_facturacion` son listas de esos mismos productos. Cada categoría: `nombre`, `items`, `facturado` y `participacion`. `ventas` y `reservas`: listas, ordenadas por código. Los importes y los porcentajes, como `Decimal` (D-1060). |
| D-1068 | **Cómo se prueba el cálculo.** Pruebas de integración de `datos_del_informe` sobre la base de prueba. Las ventas (con sus importes ya calculados), sus renglones, el historial de descuentos, las reservas, los productos y las categorías se guardan directamente en la base (como D-1051), con fechas fijas en hora de Argentina; se comparan los datos devueltos. |
| D-1069 | **Lo que no tiene el informe** (respuestas del autor 717 y 718 b, 21/11/2026). Sin tabla de ingresos y pérdidas por semana (CU-54 paso 3) ni tabla por descuento con su monto resignado (CU-54 paso 5, CU-55 paso 6): los modelos del autor muestran el total de descuentos otorgados y el descuento promedio de cada producto. El informe a pedido abarca al menos dos meses (aclaración del autor del 21/11/2026; se controla en el paso 6). Cambios al TF, en la sección 5. |

---

## 3. Casos de prueba

### 1. Qué cuenta en cada mes (D-1059)

#### CP-1972 — Las ventas de cada mes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1972)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las ventas de cada mes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica en qué mes cuenta cada venta como exitosa y como anulada, con los bordes del mes en hora de Argentina, y las registradas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1059, D-1067; CU-54 paso 2, CU-55 paso 5</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ventas de cajero1, guardadas directamente en la base: VTA-00000001, exitosa, del 01/10/2026 a las 00:00; VTA-00000002, exitosa, del 31/10/2026 a las 23:59; VTA-00000003, exitosa, del 30/09/2026 a las 23:59; VTA-00000004, exitosa, del 01/11/2026 a las 00:00; VTA-00000005, del 10/10/2026 a las 10:00, anulada el 10/10/2026 a las 12:00; VTA-00000006, del 20/09/2026 a las 10:00, anulada el 05/10/2026 a las 09:00; VTA-00000007, del 25/10/2026 a las 10:00, anulada el 03/11/2026 a las 09:00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Calcular los datos del período del 01/09/2026 al 30/09/2026.</td></tr><tr><td>3</td><td>Calcular los datos del período del 01/11/2026 al 30/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1 (octubre): 3 exitosas (VTA-00000001, VTA-00000002 y VTA-00000007), 2 anuladas (VTA-00000005 y VTA-00000006) y 5 registradas. Paso 2 (septiembre): 2 exitosas (VTA-00000003 y VTA-00000006), 0 anuladas y 2 registradas. Paso 3 (noviembre): 1 exitosa (VTA-00000004), 1 anulada (VTA-00000007) y 2 registradas. En los tres, el mes y el total tienen los mismos números.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1973 — Las reservas de cada mes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1973)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las reservas de cada mes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada reserva cuente en el mes de su fecha de finalización, como exitosa si se confirmó y como anulada si se anuló, y que las pendientes no cuenten.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1059, D-1067</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Reservas de Juan Pérez, guardadas directamente en la base: RVA-00000001, del 30/09/2026 a las 18:00, confirmada el 01/10/2026 a las 09:00; RVA-00000002, del 10/10/2026 a las 10:00, anulada el 11/10/2026 a las 10:00; RVA-00000003, del 30/10/2026 a las 10:00, confirmada el 02/11/2026 a las 10:00; RVA-00000004, del 31/10/2026 a las 12:00, pendiente; RVA-00000005, del 05/10/2026 a las 09:00, confirmada el 05/10/2026 a las 11:00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Calcular los datos del período del 01/09/2026 al 30/09/2026.</td></tr><tr><td>3</td><td>Calcular los datos del período del 01/11/2026 al 30/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1 (octubre): 2 reservas exitosas (RVA-00000001 y RVA-00000005), 1 anulada (RVA-00000002) y 3 registradas. Paso 2 (septiembre): 0, 0 y 0. Paso 3 (noviembre): 1 exitosa (RVA-00000003), 0 anuladas y 1 registrada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Los importes (D-1060)

#### CP-1974 — Los importes de un mes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1974)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los importes de un mes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la facturación, las ganancias, las pérdidas bajo costo, las pérdidas por anulaciones (con lo que suman las anuladas de un mes anterior, también una devolución de una venta bajo costo), el resultado neto y el margen de un mes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1059, D-1060, D-1067; CU-54 paso 3, CU-55 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ventas de cajero1, guardadas directamente en la base. Exitosas de octubre de 2026: VTA-00000001 (05/10, total 10.000,00, ganancia 2.500,00), VTA-00000002 (12/10, total 4.000,00, pérdida 300,00) y VTA-00000003 (20/10, total 6.000,00, ganancia 1.500,00). Anuladas en octubre: VTA-00000004 (08/10, total 3.584,00, ganancia 1.184,00; anulada el 09/10 por &quot;Mercadería defectuosa&quot;, pérdida por anulación 2.400,00); VTA-00000005 (15/09, total 3.584,00, ganancia 1.184,00; anulada el 10/10 por &quot;Mercadería defectuosa&quot;, pérdida por anulación 2.400,00); VTA-00000006 (22/09, total 5.000,00, ganancia 1.000,00; anulada el 12/10 por &quot;Devolución&quot;); VTA-00000007 (25/09, total 2.000,00, pérdida 400,00; anulada el 14/10 por &quot;Devolución&quot;). VTA-00000008 (28/09, total 2.000,00, pérdida 400,00; anulada el 05/11 por &quot;Devolución&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Calcular los datos del período del 01/11/2026 al 30/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1 (octubre): facturación 20.000,00; ganancias 4.000,00; pérdidas bajo costo 300,00; pérdidas por anulaciones 6.584,00 (2.400,00 de VTA-00000004, de octubre; 2.400,00 + 1.184,00 de VTA-00000005; 0 + 1.000,00 de VTA-00000006; 0 − 400,00 de VTA-00000007); resultado neto −2.884,00; margen 18,5 %. Paso 2 (noviembre, solo la devolución de VTA-00000008): 0 exitosas y 1 anulada; facturación, ganancias y pérdidas bajo costo 0,00; pérdidas por anulaciones −400,00; resultado neto 400,00; sin margen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1975 — Un período de varios meses

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1975)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un período de varios meses</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos de cada mes de un período de varios meses, en orden, con un mes sin operaciones y una venta anulada dos meses después, y que el total sume los meses y calcule su margen sobre los totales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1059, D-1060, D-1065, D-1067; CU-55 pasos 5 y 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ventas de cajero1, guardadas directamente en la base: VTA-00000001, exitosa (10/08/2026, total 1.000,00, ganancia 300,00); VTA-00000002 (20/08/2026, total 3.000,00, ganancia 1.000,00), anulada el 15/10/2026 por &quot;Mercadería defectuosa&quot; (pérdida por anulación 2.000,00); VTA-00000003, exitosa (05/10/2026, total 2.000,00, ganancia 500,00); VTA-00000004, exitosa (06/10/2026, total 1.000,00, pérdida 100,00). En septiembre, ninguna operación.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/08/2026 al 31/10/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Tres meses, en orden: agosto (del 01/08 al 31/08/2026): 2 exitosas, 0 anuladas, 2 registradas; facturación 4.000,00; ganancias 1.300,00; pérdidas bajo costo y por anulaciones 0,00; resultado neto 1.300,00; margen 32,5 %. Septiembre (del 01/09 al 30/09/2026): todo en 0, sin margen. Octubre (del 01/10 al 31/10/2026): 2 exitosas, 1 anulada, 3 registradas; facturación 3.000,00; ganancias 500,00; pérdidas bajo costo 100,00; pérdidas por anulaciones 3.000,00 (2.000,00 + 1.000,00); resultado neto −2.600,00; margen 13,3 %. Total (del 01/08 al 31/10/2026): 4 exitosas, 1 anulada, 5 registradas; facturación 7.000,00; ganancias 1.800,00; pérdidas bajo costo 100,00; pérdidas por anulaciones 3.000,00; resultado neto −1.300,00; margen 24,3 % (1.700,00 / 7.000,00, no la suma de los márgenes). Hay operaciones en el período.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. El período anterior y las variaciones (D-1061)

#### CP-1976 — El período anterior

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1976)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El período anterior</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el período anterior tenga la misma cantidad de meses y termine justo antes del período, también cruzando el año, y que sus datos se calculen con las mismas reglas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1059, D-1060, D-1061, D-1067</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ventas de cajero1, guardadas directamente en la base: VTA-00000001, exitosa (15/09/2026, total 1.000,00, ganancia 200,00); VTA-00000002 (20/09/2026, total 3.000,00, ganancia 600,00), anulada el 10/10/2026 por &quot;Devolución&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Calcular los datos del período del 01/05/2026 al 31/10/2026.</td></tr><tr><td>3</td><td>Calcular los datos del período del 01/01/2027 al 28/02/2027.</td></tr><tr><td>4</td><td>Calcular los datos del período del 01/03/2026 al 31/03/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el anterior va del 01/09/2026 al 30/09/2026, con 2 exitosas (VTA-00000002 se anuló en octubre), 0 anuladas, 2 registradas, facturación 4.000,00, ganancias 800,00, pérdidas 0,00, resultado neto 800,00 y margen 20,0 %. Paso 2: el anterior va del 01/11/2025 al 30/04/2026, todo en 0 y sin margen. Paso 3: el anterior va del 01/11/2026 al 31/12/2026. Paso 4: el anterior va del 01/02/2026 al 28/02/2026.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1977 — Las variaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1977)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las variaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las variaciones en porcentaje y en puntos porcentuales, el redondeo, el resultado neto anterior negativo y el anterior en 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1060, D-1061, D-1067</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ventas de cajero1, guardadas directamente en la base; cada paso con sus propias ventas, sin las de los otros pasos. Paso 1: en septiembre de 2026, 4 exitosas de total 2.500,00 y ganancia 500,00 cada una; en octubre, 5 exitosas de total 2.500,00 y ganancia 650,00 cada una. Paso 2: VTA-00000001 (10/08/2026, total 3.000,00, ganancia 1.000,00), anulada el 10/09/2026 por &quot;Mercadería defectuosa&quot; (pérdida por anulación 2.000,00); en septiembre, 1 exitosa (total 1.000,00, ganancia 200,00); en octubre, 1 exitosa (total 2.000,00, ganancia 700,00). Paso 3: ninguna en septiembre; en octubre, 1 exitosa (total 2.000,00, ganancia 700,00). Paso 4: en septiembre, 1 exitosa (total 8.000,00, ganancia 1.600,00); en octubre, 1 exitosa (total 7.000,00, ganancia 1.050,00).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Con los datos del paso 2, calcular el mismo período.</td></tr><tr><td>3</td><td>Con los datos del paso 3, calcular el mismo período.</td></tr><tr><td>4</td><td>Con los datos del paso 4, calcular el mismo período.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: facturación +25,0 % (12.500,00 contra 10.000,00); resultado neto +62,5 % (3.250,00 contra 2.000,00); margen +6,0 p.p. (26,0 % contra 20,0 %); ventas exitosas +25,0 % (5 contra 4). Paso 2: el resultado neto de septiembre es −2.800,00 (200,00 − 3.000,00) y el de octubre 700,00: +125,0 %; facturación +100,0 %; margen +15,0 p.p. (35,0 % contra 20,0 %); ventas exitosas 0,0 %. Paso 3: ninguna variación se puede calcular (el anterior en 0 y sin margen). Paso 4: facturación −12,5 %; resultado neto −34,4 % (−34,375, redondeado lejos del 0); margen −5,0 p.p. (15,0 % contra 20,0 %); ventas exitosas 0,0 %.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Los productos vendidos (D-1062)

#### CP-1978 — Los productos vendidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1978)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los productos vendidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la fila de cada producto vendido en las ventas exitosas: el paquete y el fraccionado por separado, el medido por peso, la categoría de primer nivel, el nombre de la última venta del período, el orden por facturado con un empate, y que las anuladas no cuenten.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1062, D-1067; CU-54 paso 4, CU-55 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Categorías: &quot;Herramientas&quot; &gt; &quot;Manuales&quot; &gt; &quot;Destornilladores&quot;; &quot;Electricidad&quot; &gt; &quot;Iluminación&quot;; &quot;Bulonería&quot;; &quot;Clavos y grapas&quot;. Productos: HER0233 &quot;Juego destornilladores x6&quot; (Destornilladores); ELE0230 &quot;Lámpara LED 12 W fría 6500 K&quot; (Iluminación; antes &quot;Lámpara LED 12 W luz fría&quot;); BUL0010 &quot;Tornillo autoperf. 8x1&quot; (caja x100)&quot; (Bulonería, por unidades) y su fraccionado BUL0010S &quot;Tornillo autoperf. 8x1&quot; (caja x100) - a granel&quot;; CLA0002 &quot;Clavo espiralado Galvanizado 2&quot;&quot; (Clavos y grapas, por peso, bolsa de 1 kg) y su fraccionado CLA0002G &quot;Clavo espiralado Galvanizado 2&quot; - a granel&quot;. Ventas de cajero1 de octubre de 2026, guardadas directamente en la base, sin descuentos: VTA-00000001, exitosa (05/10): ELE0230 &quot;Lámpara LED 12 W luz fría&quot; 10 a 3.000,00 (30.000,00) y HER0233 1 a 25.000,00. VTA-00000002, exitosa (25/10): ELE0230 &quot;Lámpara LED 12 W fría 6500 K&quot; 4 a 3.000,00 (12.000,00), BUL0010 2 a 8.000,00 (16.000,00) y BUL0010S 150 a 90,00 (13.500,00). VTA-00000003, exitosa (28/10): CLA0002G 2,50 kg a 6.400,00 (16.000,00) y HER0233 1 a 25.000,00. VTA-00000004 (12/10), anulada el 13/10: HER0233 5 a 25.000,00. VTA-00000005 (20/09), anulada el 15/10: ELE0230 100 a 3.000,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cinco productos, en este orden: HER0233 &quot;Juego destornilladores x6&quot;, Herramientas, 2, 50.000,00; ELE0230 &quot;Lámpara LED 12 W fría 6500 K&quot;, Electricidad, 14, 42.000,00; CLA0002G &quot;Clavo espiralado Galvanizado 2&quot; - a granel&quot;, Clavos y grapas, 2,50 por peso, 16.000,00; BUL0010 &quot;Tornillo autoperf. 8x1&quot; (caja x100)&quot;, Bulonería, 2, 16.000,00 (empata con el anterior: por nombre); BUL0010S &quot;Tornillo autoperf. 8x1&quot; (caja x100) - a granel&quot;, Bulonería, 150, 13.500,00. Solo CLA0002G es por peso. Ninguno tiene ventas con descuento ni descuento promedio; total de ventas con descuento 0 y descuentos otorgados 0,00. La suma de lo facturado, 137.500,00, es la facturación del mes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1979 — Los descuentos de los productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1979)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los descuentos de los productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las ventas con descuento y el descuento promedio de cada producto, desde el historial de descuentos (un producto dos veces en una venta con dos descuentos), su total y los descuentos otorgados, sin las ventas anuladas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1062, D-1067; CU-54 paso 5, CU-55 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Productos de la categoría &quot;Pinturas&quot;, &quot;Bulonería&quot; y &quot;Plomería&quot;: LAT004 &quot;Latex interior 4 L&quot;, TOR001 &quot;Caja de tornillos 6x40&quot; y PLO0150 &quot;Cinta teflón 3/4&quot;&quot;. Descuentos: &quot;Vencimiento latex&quot; (expiración, 25 %) y &quot;Verano&quot; (plazo, 20 %). Ventas de cajero1 de octubre de 2026, guardadas directamente en la base con su historial de descuentos: VTA-00000001, exitosa (10/10): LAT004 10 a 20.000,00 con &quot;Vencimiento latex&quot; (subtotal 200.000,00, descuento 50.000,00, total 150.000,00), LAT004 5 a 20.000,00 con &quot;Verano&quot; (subtotal 100.000,00, descuento 20.000,00, total 80.000,00) y TOR001 2 a 2.240,00 con &quot;Verano&quot; (subtotal 4.480,00, descuento 896,00, total 3.584,00). VTA-00000002, exitosa (15/10), sin descuentos: LAT004 4 a 20.000,00 (80.000,00) y TOR001 3 a 2.240,00 (6.720,00). VTA-00000003, exitosa (16/10), sin descuentos: PLO0150 10 a 500,00 (5.000,00). VTA-00000004 (18/10), anulada el 19/10: TOR001 2 a 2.240,00 con &quot;Verano&quot; (descuento 896,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LAT004: cantidad 19, 2 ventas con descuento, descuento promedio 23,3 % ((10 × 25 + 5 × 20) / 15), facturado 310.000,00. TOR001: cantidad 5, 1 venta con descuento, descuento promedio 20,0 %, facturado 10.304,00. PLO0150: cantidad 10, 0 ventas con descuento, sin descuento promedio, facturado 5.000,00. Total de ventas con descuento: 3. Descuentos otorgados: 70.896,00 (50.000,00 + 20.000,00 + 896,00).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. El ranking (D-1063)

#### CP-1980 — El ranking por facturación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1980)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El ranking por facturación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los 5 productos con mayor y con menor facturación, con empates, y que con pocos productos la segunda lista no repita los de la primera.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas e inventario), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1063, D-1067; CU-54 paso 4</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Doce productos, cada uno vendido en una venta exitosa de octubre de 2026 de cajero1, guardada directamente en la base, sin descuentos, con lo facturado: &quot;Taladro percutor 650 W&quot; 90.000,00; &quot;Amoladora angular 115 mm&quot; 80.000,00; &quot;Llave de paso 1/2&quot; bronce&quot; 70.000,00; &quot;Martillo galponero 27 mm&quot; 60.000,00; &quot;Juego destornilladores x6&quot; 50.000,00; &quot;Pinza universal 8&quot;&quot; 50.000,00; &quot;Cinta métrica 5 m&quot; 40.000,00; &quot;Rodillo lana 22 cm&quot; 30.000,00; &quot;Pincel cerda N° 20&quot; 20.000,00; &quot;Cinta teflón 3/4&quot;&quot; 10.000,00; &quot;Tarugo Fischer 8 mm (bolsa x100)&quot; 10.000,00; &quot;Lámpara LED 12 W luz fría&quot; 5.000,00. Paso 2: solo las ventas de los siete primeros. Paso 3: solo las de los cuatro primeros.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Con los siete primeros, calcular el mismo período.</td></tr><tr><td>3</td><td>Con los cuatro primeros, calcular el mismo período.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: mayor facturación: Taladro, Amoladora, Llave de paso, Martillo y Juego destornilladores (empata con Pinza universal: por nombre). Menor facturación: Lámpara LED, Cinta teflón, Tarugo Fischer (empatan: por nombre), Pincel y Rodillo. Paso 2: mayor facturación, los mismos cinco; menor facturación, solo Cinta métrica y Pinza universal. Paso 3: mayor facturación, los cuatro; menor facturación, vacía.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. La facturación por categoría (D-1064)

#### CP-1981 — La facturación por categoría

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1981)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La facturación por categoría</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las categorías de primer nivel con sus ítems vendidos (un producto una vez por venta), lo facturado, la participación y el orden, sin las ventas anuladas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1064, D-1067; CU-54 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Categorías: &quot;Herramientas&quot; &gt; &quot;Manuales&quot; &gt; &quot;Destornilladores&quot;; &quot;Herramientas&quot; &gt; &quot;Eléctricas&quot;; &quot;Electricidad&quot; &gt; &quot;Iluminación&quot;; &quot;Bulonería&quot;; &quot;Pinturas&quot;. Productos: HER0233 &quot;Juego destornilladores x6&quot; (Destornilladores); HER0190 &quot;Taladro percutor 650 W&quot; (Eléctricas); ELE0230 &quot;Lámpara LED 12 W luz fría&quot; (Iluminación); BUL0010 &quot;Tornillo autoperf. 8x1&quot; (caja x100)&quot; y su fraccionado BUL0010S (Bulonería); LAT004 &quot;Latex interior 4 L&quot; (Pinturas). Ventas de cajero1 de octubre de 2026, guardadas directamente en la base: VTA-00000001, exitosa: HER0233 1 (25.000,00), HER0190 1 (75.000,00) y ELE0230 10 (30.000,00). VTA-00000002, exitosa: BUL0010 2 (16.000,00), BUL0010S 150 (13.500,00) y LAT004 en dos renglones, de dos lotes: 10 (150.000,00) y 5 (80.000,00). VTA-00000003, exitosa: ELE0230 5 (15.000,00) y HER0233 1 (25.000,00). VTA-00000004, vendida y anulada en octubre: HER0190 1 (75.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Facturación del mes 429.500,00. Cuatro categorías, en este orden: Pinturas, 1 ítem, 230.000,00, 53,6 %; Herramientas, 3 ítems, 125.000,00, 29,1 %; Electricidad, 2 ítems, 45.000,00, 10,5 %; Bulonería, 2 ítems, 29.500,00, 6,9 %.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Un período sin operaciones (D-1065)

#### CP-1982 — Un período sin operaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1982)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un período sin operaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos de un período sin operaciones, de uno que solo tiene la anulación de una venta anterior o una reserva anulada, y de uno de varios meses sin operaciones ni período anterior.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1061, D-1065, D-1067; CU-54 y CU-55 (secuencia alternativa)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Cada paso con sus propios datos, guardados directamente en la base. Paso 1: en septiembre de 2026, una venta exitosa de cajero1 (total 1.000,00, ganancia 200,00); en octubre, nada. Paso 2: VTA-00000001 (20/09/2026, total 3.000,00, ganancia 600,00), anulada el 10/10/2026 por &quot;Mercadería defectuosa&quot; (pérdida por anulación 2.400,00); en octubre, nada más. Paso 3: solo la reserva RVA-00000001 de Juan Pérez, del 10/10/2026, anulada el 11/10/2026. Paso 4: nada.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Con los datos del paso 2, calcular el mismo período.</td></tr><tr><td>3</td><td>Con los datos del paso 3, calcular el mismo período.</td></tr><tr><td>4</td><td>Calcular los datos del período del 01/08/2026 al 31/10/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: sin operaciones; todo en 0 y sin margen; sin productos, ranking ni categorías; total de ventas con descuento 0 y descuentos otorgados 0,00; sin ventas ni reservas que vincular. Variaciones: facturación −100,0 %, resultado neto −100,0 %, ventas exitosas −100,0 %; margen, no se puede calcular. Paso 2: hay operaciones: 1 anulada; facturación 0,00; pérdidas por anulaciones 3.000,00; resultado neto −3.000,00; sin margen; sin productos, ranking ni categorías. Paso 3: hay operaciones: 1 reserva anulada; sin productos. Paso 4: sin operaciones; tres meses en 0; ninguna variación se puede calcular.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Lo que se vincula (D-1066)

#### CP-1983 — Las ventas y las reservas que se vinculan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1983)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las ventas y las reservas que se vinculan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el cálculo devuelva las ventas y reservas que cuentan en el período, cada una una sola vez, sin las del período anterior ni las pendientes, y que no guarde nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (cálculo del informe con los modelos de ventas e informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1066, D-1067; RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ventas de cajero1, guardadas directamente en la base: VTA-00000001, exitosa, del 15/09/2026; VTA-00000002, exitosa, del 05/10/2026; VTA-00000003, del 10/10/2026, anulada el 12/10/2026; VTA-00000004, del 20/09/2026, anulada el 08/10/2026; VTA-00000005, del 25/10/2026, anulada el 03/11/2026; VTA-00000006, exitosa, del 02/11/2026. Reservas de Juan Pérez: RVA-00000001, confirmada el 05/10/2026; RVA-00000002, anulada el 06/10/2026; RVA-00000003, del 20/10/2026, pendiente; RVA-00000004, confirmada el 15/09/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular los datos del período del 01/10/2026 al 31/10/2026.</td></tr><tr><td>2</td><td>Calcular los datos del período del 01/10/2026 al 30/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: ventas VTA-00000002, VTA-00000003, VTA-00000004 y VTA-00000005; reservas RVA-00000001 y RVA-00000002. Paso 2: ventas VTA-00000002 a VTA-00000006 (VTA-00000005, exitosa en octubre y anulada en noviembre, una sola vez); reservas RVA-00000001 y RVA-00000002. En los dos, no se guardó ningún informe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| CU-54 paso 2, CU-55 paso 5: las ventas del período; qué cuenta en cada mes (D-1059) | CP-1972, CP-1973 |
| CU-54 paso 3, CU-55 paso 6: ingresos y pérdidas (D-1060) | CP-1974, CP-1975 |
| El período anterior y las variaciones (D-1061) | CP-1976, CP-1977 |
| CU-54 paso 4, CU-55 paso 6: los productos vendidos (D-1062) | CP-1978, CP-1979 |
| CU-54 paso 5, CU-55 paso 6: los descuentos aplicados (D-1062, D-1069) | CP-1979 |
| CU-54 paso 4: el ranking (D-1063) | CP-1980 |
| La facturación por categoría (D-1064) | CP-1981 |
| CU-54 y CU-55, secuencia alternativa: sin operaciones (D-1065) | CP-1975, CP-1982 |
| RF-16, lo que se vincula al informe (D-1066) | CP-1983 |
| La función del cálculo (D-1067) | CP-1972 a CP-1983 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.12).

| Dónde | Cambio | Decisión |
|---|---|---|
| CU-54 (descripción y paso 3) | Sin ingresos y pérdidas por semana: se calculan por mes. | D-1069 |
| CU-54 (descripción y paso 5), CU-55 (paso 6) | De los descuentos aplicados, el total otorgado en el período y el descuento promedio de cada producto, no el monto resignado por cada descuento. | D-1062, D-1069 |
| CU-54 (paso 4) | Los productos se ordenan y se rankean por facturación (5 con mayor y 5 con menor facturación), no por unidades; la cantidad es informativa. | D-1062, D-1063 |
| CU-54 (pasos 2 y 3), CU-55 (pasos 5 y 6) | Qué cuenta en cada mes: la venta exitosa en el mes en que se hizo (salvo que se anule ese mismo mes), la anulada en el mes en que se anuló, la reserva en el mes en que se confirmó o se anuló. La comparación con el período anterior de igual duración. | D-1059, D-1061 |
| CU-55 (pasos 2 a 4 y excepción 4) | El informe a pedido abarca al menos dos meses. | D-1069 |
