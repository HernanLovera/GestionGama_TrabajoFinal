# Pruebas — El PDF del informe y su registro

| | |
|---|---|
| **Módulo** | Informes estadísticos (PDF y registro del informe) |
| **Alcance de esta versión** | Paso 4 del plan del módulo (respuesta 693): la plantilla del informe, el PDF con WeasyPrint y el registro del informe con su código, su archivo y sus ventas y reservas. El encabezado (D-1081), el pie (D-1082), los números (D-1083), las secciones y las páginas (D-1084), el período sin operaciones (D-1085), generar el informe (D-1086), el código (D-1087), el HTML del informe (D-1088) y cómo se prueba (D-1089). |
| **Código de pruebas** | `apps/informes/tests/test_pdf.py` |
| **Documentos relacionados** | [PRUEBAS_informes_modelos.md](PRUEBAS_informes_modelos.md) (el modelo), [PRUEBAS_informes_calculo.md](PRUEBAS_informes_calculo.md) (los datos), [PRUEBAS_informes_graficos.md](PRUEBAS_informes_graficos.md) (los gráficos), `docs/Informe_Ventas_Modelo.pdf` y `docs/Informe_Ventas_Modelo_Rango.pdf` (los modelos del autor) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1994 y D-1081 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Generar un informe: el registro con su código, su usuario, su fecha, su período, su archivo PDF y sus ventas y reservas, y que si el PDF falla no quede nada (D-1086, D-1087). El HTML del informe: el encabezado, el pie, los números, las secciones y los avisos (D-1081 a D-1085, D-1088).
- **Cómo.** Pruebas de integración de `InformeVenta.generar` sobre la base de prueba, con ventas guardadas directamente (como D-1068) y la fecha y hora fijas; el PDF se guarda en una carpeta temporal (como D-1051), se verifica que sea un PDF y se cuentan sus páginas con WeasyPrint. Pruebas de `html_del_informe` con los datos y los gráficos armados a mano, con la forma de `datos_del_informe` y `graficos_del_informe`; se lee el HTML (D-1089). Las pruebas no leen el texto del PDF (no está instalado pypdf): el aspecto lo revisa el autor en un PDF de muestra (respuesta 774).
- **Datos.** Los números de los modelos del autor; ventas de cajero1 y la gerente Gabriela Gómez, de 2026.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1081 | **El encabezado** (respuesta del autor 767, 21/11/2026; modelos del autor). En todas las páginas: a la izquierda, el logo (`static/img/icono_gestiongama_1024.png`, agregado por el autor), &quot;GAMA FERRETERÍA&quot; y debajo &quot;Dirección del local · CUIT 00-00000000-0 · Tel. (0000) 000-0000&quot;, escrito fijo en la plantilla (datos de relleno, que se nota que no son reales); a la derecha, el título, &quot;INFORME MENSUAL DE VENTAS&quot; (un mes) o &quot;INFORME DE VENTAS POR PERÍODO&quot; (varios meses), y debajo &quot;Período: 01/10/2026 al 31/10/2026&quot;. |
| D-1082 | **El pie** (respuesta del autor 768, 21/11/2026). En todas las páginas. El mensual, que es siempre automático: &quot;Generado por GestionGama+ · 01/11/2026 00:05 · Generación automática&quot;. El de período, que es siempre a pedido: &quot;Generado por GestionGama+ · Solicitud manual · 20/11/2026 22:05 · Usuario: Gabriela Gómez&quot; (el nombre y el apellido del usuario). A la derecha, &quot;Página 1 de 3&quot;. La fecha y hora es la de creación del informe. |
| D-1083 | **Los números de las tablas y los recuadros** (respuesta del autor 769 b, 21/11/2026). Montos con dos decimales, como el resto del sistema (&quot;$ 13.233.665,00&quot;; los negativos, &quot;−$ 2.884,00&quot;); debajo de las tablas del comparativo, &quot;Montos en pesos argentinos (ARS).&quot;. Porcentajes y márgenes con un decimal (&quot;29,9 %&quot;); sin margen, &quot;—&quot;. Variaciones con su signo: &quot;+17,3 % vs. mes anterior&quot;, &quot;−12,5 % vs. período anterior&quot;, &quot;+0,9 p.p. vs. mes anterior&quot;, &quot;0,0 % vs. mes anterior&quot;; si no se pueden calcular, &quot;— vs. mes anterior&quot;. Cantidades: por unidades, enteras con punto de miles (&quot;1.450&quot;); por peso, con &quot;kg&quot; y sin ceros sobrantes (&quot;38,75 kg&quot;, &quot;3,5 kg&quot;). Descuento promedio, &quot;10,0 %&quot; o &quot;—&quot;. Los números sobre las barras y los puntos de los gráficos siguen D-1074. |
| D-1084 | **Las secciones y las páginas** (respuesta del autor 772, 21/11/2026; modelos del autor). A4 vertical. **Mensual:** página 1, &quot;1. Resumen del período&quot; (cuatro recuadros: facturación total, resultado neto, margen bruto y ventas exitosas, cada uno con su variación &quot;vs. mes anterior&quot;), &quot;2. Comparativo mensual&quot; (una tabla del mes del informe, &quot;Mes actual — Octubre 2026&quot;, y otra del anterior, &quot;Mes anterior — Septiembre 2026&quot;, con las columnas Ventas y Reservas: exitosas, anuladas, registradas, y en Ventas los importes y el margen; en Reservas, &quot;—&quot; en los importes), &quot;3. Operaciones: mes actual vs. mes anterior&quot; y &quot;4. Valores monetarios: mes actual vs. mes anterior&quot; (los gráficos de ingresos y de pérdidas, lado a lado); página 2, &quot;5. Productos vendidos en el mes&quot; y &quot;6. Ranking de productos (por facturación)&quot;; página 3, &quot;7. Facturación por categoría&quot; (el anillo y la tabla). **Por período:** página 1, &quot;1. Resumen del período&quot; (los recuadros &quot;vs. período anterior&quot; y la nota &quot;Período anterior de igual duración: 01/11/2025 al 30/04/2026.&quot;) y &quot;2. Comparativo mensual&quot; (una columna por mes, &quot;May 2026&quot;, y &quot;Total período&quot;; filas Ventas, Reservas y Resultados económicos; nota &quot;Montos en pesos argentinos (ARS). El margen bruto del total se calcula sobre los totales del período.&quot;; con más de 6 meses, dos tablas: los primeros 6 meses, y los demás con &quot;Total período&quot;, respuesta 775 a); página 2, &quot;3. Evolución de operaciones&quot;, &quot;4. Evolución de facturación y resultado neto&quot; y &quot;5. Evolución de pérdidas&quot;; página 3, &quot;6. Productos vendidos en el período&quot; y &quot;7. Ranking de productos (por facturación)&quot;; página 4, &quot;8. Facturación por categoría&quot;. **Productos:** columnas Código, Producto, Categoría, Cantidad, Ventas c/ descuento, Desc. prom. y Facturado; la fila TOTAL con el total de ventas con descuento y lo facturado; debajo, &quot;Ordenado por facturación. Cantidades en unidades, salvo que se indique otra unidad de medida. Descuentos otorgados en el período: $ 305.160,00.&quot;. **Ranking:** &quot;5 productos con mayor facturación&quot; y &quot;5 productos con menor facturación&quot;, con Producto, Cantidad y Facturado; si la segunda queda vacía, &quot;No hay otros productos vendidos en el período.&quot; (respuesta 715 b). **Categorías:** Categoría, Ítems vendidos, Facturado y Participación; la fila TOTAL con los ítems, lo facturado y &quot;100,0 %&quot;. Una tabla que no entra en la página sigue en la siguiente y repite su fila de títulos. Letra: Liberation Sans, Arial, Helvetica o la sans-serif del sistema (en el servidor, el paquete `fonts-liberation`, paso 11). La plantilla, `apps/informes/templates/informes/informe.html`, con los estilos adentro y sin recursos de afuera; el logo se lee del disco. |
| D-1085 | **El período sin operaciones** (CU-54 y CU-55, secuencia alternativa; respuesta del autor 773, 21/11/2026; con D-1065 y D-1077). Sin ninguna operación: un recuadro en la página 1, debajo del encabezado, &quot;No se registraron operaciones en el período.&quot;; los números en 0. Sin ventas exitosas (aunque haya otras operaciones): en productos, ranking y categorías, &quot;No se registraron ventas en el período.&quot; en lugar de las tablas y del anillo. |
| D-1086 | **Generar el informe** (respuesta del autor 770, 21/11/2026; la operación, consultada aparte por no estar documentada). `InformeVenta.generar(desde, hasta, usuario=None)`: calcula los datos (D-1067) y los gráficos (D-1070); después, en una transacción, toma el código siguiente (D-1087), arma el HTML (D-1088) y el PDF, y guarda el informe con ese código, sin usuario y automático si no se indica usuario (si se indica, manual, con ese usuario), la fecha y hora del momento, el período, el archivo `informes/INF-00000001.pdf` y sus ventas y reservas (D-1066); devuelve el informe. El PDF lleva el código (en sus datos), por eso se arma dentro de la transacción, después de tomarlo; si el PDF o el guardado fallan, no se guarda nada (ni el informe, ni el archivo, ni los vínculos) (corregido al implementar, respuesta 778). Que el período sea válido (de 2 a 12 meses, no futuro) lo controla el formulario del paso 6; el automático, la tarea del paso 5. |
| D-1087 | **El código del informe** (respuesta del autor 771 a, 21/11/2026; completa D-1048). `siguiente_codigo` (de ventas) recibe un parámetro opcional con el nombre del campo del código; si no se indica, sigue siendo `cod_` y el nombre del modelo, y las ventas, reservas, pedidos y consultas no cambian. El informe la llama con el prefijo &quot;INF&quot; y el campo `cod_informe`: INF-00000001, INF-00000002…, el más alto + 1, con el mismo bloqueo que evita dos códigos iguales al mismo tiempo. |
| D-1088 | **El HTML del informe** (respuesta del autor 770, 21/11/2026; la función, consultada aparte por no estar documentada). `html_del_informe(datos, graficos, codigo, fecha_hora, usuario)`, en `apps/informes/pdf.py` (nuevo): completa la plantilla (D-1084) con los datos, los gráficos, el código, la fecha y hora de creación y el usuario (o ninguno, en el automático), y devuelve el HTML. La plantilla es la base fija; la función solo la completa. Los textos se escapan. |
| D-1089 | **Cómo se prueba** (respuesta del autor 774, 21/11/2026). `generar`, con ventas guardadas directamente, la fecha y hora fijas y los archivos en una carpeta temporal: el registro, el código, el archivo (empieza con &quot;%PDF&quot;; las páginas, contadas con WeasyPrint), los vínculos y que si el PDF falla no quede nada. `html_del_informe`, con los datos y los gráficos armados a mano: se leen los textos del HTML. El autor revisa el aspecto en un PDF de muestra antes de aprobar la implementación. |

---

## 3. Casos de prueba

### 1. Generar el informe (D-1086, D-1087)

#### CP-1994 — Generar el informe mensual automático

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1994)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Generar el informe mensual automático</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que generar un informe de un mes sin usuario guarde el informe automático con su código, su fecha, su período, su PDF de tres páginas y sus ventas y reservas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (generación del informe con los modelos de ventas, inventario e informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1084, D-1086, D-1087, D-1066; CU-54 pasos 2 a 7; RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La categoría &quot;Herramientas&quot; con el producto HER0190 &quot;Taladro percutor 650 W&quot;. Ventas de cajero1, guardadas directamente en la base: VTA-00000001, exitosa, del 15/09/2026 (HER0190 1 a 1.000,00, ganancia 200,00); VTA-00000002, exitosa, del 10/10/2026 (HER0190 2 a 1.500,00, ganancia 900,00); VTA-00000003, del 12/10/2026, anulada el 13/10/2026 (HER0190 1 a 1.500,00). La reserva RVA-00000001 de Juan Pérez, confirmada el 20/10/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026 a las 00:05, generar el informe del 01/10/2026 al 31/10/2026, sin usuario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se guarda INF-00000001, automático, sin usuario, creado el 01/11/2026 a las 00:05, del período 01/10/2026 al 31/10/2026, con el archivo &quot;informes/INF-00000001.pdf&quot;, que existe en la carpeta, empieza con &quot;%PDF&quot; y tiene 3 páginas. Sus ventas: VTA-00000002 y VTA-00000003; su reserva: RVA-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1995 — Generar el informe por período a pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1995)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Generar el informe por período a pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que generar un informe de varios meses con un usuario guarde el informe manual con el código siguiente al más alto, su PDF de cuatro páginas y sus ventas, y que se pueda generar otro del mismo período.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (generación del informe con los modelos de ventas, inventario e informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1084, D-1086, D-1087, D-1048; CU-55 pasos 5 a 7; RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-1994, sin la reserva. La gerente Gabriela Gómez (gerente@gama.com). El informe automático INF-00000007, guardado directamente en la base (del 01/08/2026 al 31/08/2026).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 20/11/2026 a las 22:05, generar el informe del 01/09/2026 al 31/10/2026, de la gerente.</td></tr><tr><td>2</td><td>A las 22:10, generar otra vez el mismo informe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se guarda INF-00000008, manual, de la gerente, creado el 20/11/2026 a las 22:05, del período 01/09/2026 al 31/10/2026, con el archivo &quot;informes/INF-00000008.pdf&quot;, que empieza con &quot;%PDF&quot; y tiene 4 páginas; sus ventas: VTA-00000001, VTA-00000002 y VTA-00000003; sin reservas. Paso 2: se guarda INF-00000009, con su propio archivo; los dos informes quedan guardados.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1996 — Si el PDF falla no se guarda nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1996)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el PDF falla no se guarda nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si armar el PDF falla, no quede guardado el informe, ni su archivo, ni sus vínculos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (generación del informe con los modelos de ventas e informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1086</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal. Armar el PDF falla (simulado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-1994.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar el informe del 01/10/2026 al 31/10/2026, sin usuario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se lanza el error. No hay informes, ni vínculos con ventas o reservas, ni archivos en la carpeta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. El HTML del informe (D-1081 a D-1085, D-1088)

#### CP-1997 — El encabezado y el pie del mensual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1997)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El encabezado y el pie del mensual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el logo, el nombre, los datos de relleno, el título, el período y el pie del informe automático, y el contador de páginas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (HTML del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1081, D-1082, D-1088</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos del modelo mensual (los de CP-1999), del 01/10/2026 al 31/10/2026, con gráficos de prueba; el código INF-00000001, creado el 01/11/2026 a las 00:05, sin usuario.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del informe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El HTML tiene el logo (una imagen de &quot;icono_gestiongama_1024.png&quot;), &quot;GAMA FERRETERÍA&quot;, &quot;Dirección del local · CUIT 00-00000000-0 · Tel. (0000) 000-0000&quot;, &quot;INFORME MENSUAL DE VENTAS&quot;, &quot;Período: 01/10/2026 al 31/10/2026&quot; y &quot;Generado por GestionGama+ · 01/11/2026 00:05 · Generación automática&quot;; no dice &quot;Usuario&quot;. Los estilos cuentan las páginas (&quot;Página&quot; con la página y el total).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1998 — El encabezado y el pie del de período

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1998)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El encabezado y el pie del de período</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el título, el período, la nota del período anterior y el pie del informe a pedido, con el usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (HTML del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1081, D-1082, D-1084, D-1088</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos del modelo por período (los de CP-2000), del 01/05/2026 al 31/10/2026, con el anterior del 01/11/2025 al 30/04/2026 y gráficos de prueba; el código INF-00000002, creado el 20/11/2026 a las 22:05, por la gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del informe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El HTML tiene &quot;INFORME DE VENTAS POR PERÍODO&quot;, &quot;Período: 01/05/2026 al 31/10/2026&quot;, &quot;Período anterior de igual duración: 01/11/2025 al 30/04/2026.&quot; y &quot;Generado por GestionGama+ · Solicitud manual · 20/11/2026 22:05 · Usuario: Gabriela Gómez&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1999 — El resumen y el comparativo del mensual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1999)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El resumen y el comparativo del mensual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los cuatro recuadros con sus variaciones, las dos tablas del comparativo con los montos de dos decimales, las secciones y los gráficos del mensual; también variaciones negativas, en 0 y que no se pueden calcular.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (HTML del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1083, D-1084, D-1088</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos del modelo mensual, del 01/10/2026 al 31/10/2026. Octubre: ventas 186 exitosas, 9 anuladas, 195 registradas; reservas 14, 3 y 17; facturación 13.233.665,53; ganancias 4.045.167,00; pérdidas bajo costo 48.350,00 y por anulaciones 61.200,00; resultado neto 3.935.617,00; margen 30,2 %. Septiembre: 171, 12 y 183; 11, 2 y 13; 11.285.394,00; 3.379.520,00; 72.900,00; 95.400,00; 3.211.220,00; 29,3 %. Variaciones: facturación +17,3; resultado neto +22,6; margen +0,9; exitosas +8,8. Paso 2: variaciones −12,5; 0,0; sin margen; sin calcular. Los gráficos de prueba de cada sección.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del informe.</td></tr><tr><td>2</td><td>Con las variaciones del paso 2, armar el HTML.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los recuadros: &quot;Facturación total&quot; &quot;$ 13.233.665,53&quot; &quot;+17,3 % vs. mes anterior&quot;; &quot;Resultado neto&quot; &quot;$ 3.935.617,00&quot; &quot;+22,6 % vs. mes anterior&quot;; &quot;Margen bruto&quot; &quot;30,2 %&quot; &quot;+0,9 p.p. vs. mes anterior&quot;; &quot;Ventas exitosas&quot; &quot;186&quot; &quot;+8,8 % vs. mes anterior&quot;. Las tablas &quot;Mes actual — Octubre 2026&quot; y &quot;Mes anterior — Septiembre 2026&quot;, cada una con las filas Total exitosas, Total anuladas, Total registradas (ventas y reservas), Facturación total, Ganancias totales, Pérdidas por ventas bajo costo, Pérdidas por anulaciones, Resultado neto y Margen bruto, y &quot;—&quot; en la columna Reservas de los importes; en octubre, &quot;$ 13.233.665,53&quot;, &quot;$ 4.045.167,00&quot;, &quot;$ 48.350,00&quot;, &quot;$ 61.200,00&quot;, &quot;$ 3.935.617,00&quot; y &quot;30,2 %&quot;. &quot;Montos en pesos argentinos (ARS).&quot;. Las secciones, en orden, de &quot;1. Resumen del período&quot; a &quot;7. Facturación por categoría&quot;, y los gráficos de operaciones, ingresos, pérdidas y categorías. Paso 2: &quot;−12,5 % vs. mes anterior&quot;, &quot;0,0 % vs. mes anterior&quot; y dos veces &quot;— vs. mes anterior&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2000 — El comparativo del de período

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2000)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El comparativo del de período</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la tabla de los meses con el total del período, sus notas, las secciones del de período y la división en dos tablas con más de seis meses.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (HTML del informe), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1083, D-1084, D-1088</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos del modelo por período, de mayo a octubre de 2026 (facturación de mayo 9.184.560,00 a octubre 13.233.665,00; total 64.190.144,00; margen del total 29,2 %). Paso 2: de mayo a diciembre de 2026 (8 meses; noviembre y diciembre con 1.000,00 de facturación cada uno).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del informe.</td></tr><tr><td>2</td><td>Con los ocho meses, armar el HTML.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: una tabla del comparativo, con las columnas &quot;May 2026&quot; a &quot;Oct 2026&quot; y &quot;Total período&quot;, las filas Ventas (Exitosas, Anuladas, Registradas), Reservas (las mismas) y Resultados económicos; &quot;$ 9.184.560,00&quot; en mayo y &quot;$ 64.190.144,00&quot; en el total; &quot;29,2 %&quot;; la nota &quot;Montos en pesos argentinos (ARS). El margen bruto del total se calcula sobre los totales del período.&quot;. El recuadro &quot;Facturación total $ 64.190.144,00 +26,8 % vs. período anterior&quot; (mutación 4 de informes, respuesta 779). Las secciones, en orden, de &quot;1. Resumen del período&quot; a &quot;8. Facturación por categoría&quot;, y los gráficos de operaciones, facturación, pérdidas y categorías. Paso 2: dos tablas: la primera de &quot;May 2026&quot; a &quot;Oct 2026&quot;, sin &quot;Total período&quot;; la segunda, &quot;Nov 2026&quot;, &quot;Dic 2026&quot; y &quot;Total período&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2001 — Los productos, el ranking y las categorías

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2001)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los productos, el ranking y las categorías</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las filas de los productos con sus cantidades y montos, la fila TOTAL, la nota con los descuentos otorgados, el ranking (también con la segunda lista vacía), la tabla de categorías y un nombre con caracteres especiales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (HTML del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1083, D-1084, D-1088; CU-54 pasos 4 y 5</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/10/2026 al 31/10/2026. Productos: ELE0112 &quot;Cable unipolar 2,5 mm (rollo 100 m)&quot;, Electricidad, 38, 6 ventas con descuento, 8,0 %, 2.537.240,00; BUL0010S &quot;Tornillo autoperf. 8x1&quot; (caja x100) - a granel&quot;, Bulonería, 1450, 0, sin promedio, 108.750,00; CLA0002G &quot;Clavo espiralado Galvanizado 2&quot; - a granel&quot;, Clavos y grapas, 38,75 por peso, 2, 5,0 %, 152.600,00; HER0300 &quot;Pinza &amp; &lt;corte&gt;&quot;, Herramientas, 3, 0, sin promedio, 45.000,50. Total de ventas con descuento 8; descuentos otorgados 305.160,00. Mayor facturación: los cuatro; menor: ninguno. Categorías: Electricidad, 6 ítems, 2.537.240,00, 89,2 %; Bulonería, 10, 108.750,00, 3,8 %; Clavos y grapas, 2, 152.600,00, 5,4 %; Herramientas, 3, 45.000,50, 1,6 %.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del informe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La tabla de productos tiene las columnas Código, Producto, Categoría, Cantidad, Ventas c/ descuento, Desc. prom. y Facturado, y las filas: &quot;ELE0112&quot;, &quot;38&quot;, &quot;6&quot;, &quot;8,0 %&quot;, &quot;$ 2.537.240,00&quot;; &quot;BUL0010S&quot;, &quot;1.450&quot;, &quot;0&quot;, &quot;—&quot;, &quot;$ 108.750,00&quot;; &quot;CLA0002G&quot;, &quot;38,75 kg&quot;, &quot;2&quot;, &quot;5,0 %&quot;, &quot;$ 152.600,00&quot;; &quot;HER0300&quot;, &quot;Pinza &amp; &lt;corte&gt;&quot; (escrito como texto), &quot;3&quot;, &quot;$ 45.000,50&quot;. La fila TOTAL: &quot;8&quot; y la facturación del mes. La nota: &quot;Ordenado por facturación. Cantidades en unidades, salvo que se indique otra unidad de medida. Descuentos otorgados en el período: $ 305.160,00.&quot;. El ranking: &quot;5 productos con mayor facturación&quot; con los cuatro, y &quot;5 productos con menor facturación&quot; con &quot;No hay otros productos vendidos en el período.&quot;. La tabla de categorías: Categoría, Ítems vendidos, Facturado y Participación, con &quot;Electricidad&quot;, &quot;6&quot;, &quot;$ 2.537.240,00&quot;, &quot;89,2 %&quot;, y la fila TOTAL con &quot;21&quot; y &quot;100,0 %&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2002 — Los avisos sin operaciones y sin ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2002)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los avisos sin operaciones y sin ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el aviso de un período sin operaciones y el de un período sin ventas exitosas, en lugar de las tablas y del anillo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (HTML del informe), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1085, D-1088; CU-54 y CU-55 (secuencia alternativa)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de un informe del 01/10/2026 al 31/10/2026 sin operaciones, sin productos ni categorías, y sin anillo. Paso 2: con 1 venta anulada (pérdida por anulación 3.000,00), sin ventas exitosas.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del informe.</td></tr><tr><td>2</td><td>Con la venta anulada, armar el HTML.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No se registraron operaciones en el período.&quot;; tres veces &quot;No se registraron ventas en el período.&quot; (productos, ranking y categorías), sin esas tablas; los recuadros en &quot;$ 0,00&quot; y el margen &quot;—&quot;. Paso 2: sin el aviso de operaciones; tres veces &quot;No se registraron ventas en el período.&quot;; &quot;$ 3.000,00&quot; en las pérdidas por anulaciones y el recuadro &quot;Resultado neto −$ 3.000,00&quot; (mutación 4 de informes, respuesta 779).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| CU-54 pasos 2 a 7, CU-55 pasos 5 a 7, RF-16: generar y registrar el informe (D-1086) | CP-1994, CP-1995, CP-1996 |
| El código del informe (D-1087) | CP-1994, CP-1995 |
| El encabezado y el pie (D-1081, D-1082) | CP-1997, CP-1998 |
| Los números (D-1083) | CP-1999, CP-2000, CP-2001, CP-2002 |
| Las secciones y las páginas (D-1084) | CP-1994, CP-1995, CP-1999, CP-2000, CP-2001 |
| CU-54 y CU-55, secuencia alternativa: sin operaciones (D-1085) | CP-2002 |
| El HTML del informe (D-1088) | CP-1997 a CP-2002 |

---

## 5. Cambios a realizar en la documentación del TF

Ninguno nuevo en este paso: los del informe ya están en las secciones 5 de [PRUEBAS_informes_calculo.md](PRUEBAS_informes_calculo.md) y [PRUEBAS_informes_graficos.md](PRUEBAS_informes_graficos.md).
