# Pruebas — El informe mensual automático

| | |
|---|---|
| **Módulo** | Informes estadísticos (informe automático) |
| **Alcance de esta versión** | Paso 5 del plan del módulo (respuesta 693): el informe mensual automático del CU-54. La tarea de cada noche (D-1100), el correo al gerente (D-1101), los avisos del sistema (D-1102), las fallas (D-1103), dónde va (D-1104) y cómo se prueba (D-1105). |
| **Código de pruebas** | `apps/informes/tests/test_automatico.py` |
| **Documentos relacionados** | [PRUEBAS_informes_pdf.md](PRUEBAS_informes_pdf.md) (generar el informe, D-1086), [PRUEBAS_informes_calculo.md](PRUEBAS_informes_calculo.md) (el período sin operaciones, D-1065) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2011 y D-1100 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** La tarea que genera el informe del último mes cerrado: cuándo lo genera y cuándo no, el correo al gerente con el PDF, los avisos del sistema y las fallas del correo y de la generación (D-1100 a D-1103), y su programación (D-1104).
- **Cómo.** Pruebas de integración de la tarea, llamada con una fecha fija, con ventas guardadas directamente en la base (como D-1068) y los archivos en una carpeta temporal (como D-1051). Los correos quedan guardados en memoria; los avisos, en un oyente de prueba del anuncio de operaciones (como en ventas). Las fallas se simulan (D-1105).
- **Datos.** Ventas de una ferretería de septiembre y octubre de 2026; la gerente Gabriela Gómez.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1100 | **La tarea de cada noche** (CU-54; respuestas del autor 798, 799 y 803, 21/11/2026). Corre todos los días a las 00:10 (hora de Buenos Aires), después de la de descuentos (00:00) y la de lotes (00:05). Mira el último mes cerrado (el anterior al de la fecha): si todavía no tiene un informe automático, lo genera, sin usuario (`InformeVenta.generar`, D-1086); si ya lo tiene, no hace nada. Así el día 1 genera el del mes que terminó y, si el servidor estuvo apagado ese día, lo genera la primera noche en que vuelve a correr. Solo el último mes cerrado, nunca los anteriores. Un solo automático por mes (los manuales pueden repetirse, D-1048, y no cuentan). Un mes sin operaciones se genera igual (D-1065, D-1085; CU-54, secuencia alternativa). |
| D-1101 | **El correo al gerente** (CU-54 paso 8; respuesta del autor 800, 21/11/2026). Al gerente: hay uno solo y siempre está activo (el rol de gerente no se asigna a otro usuario y el gerente no se da de baja; corregido, respuesta 807). Asunto: &quot;Informe mensual de ventas — Octubre 2026&quot; (el mes y el año del período). Cuerpo: &quot;Se generó el informe mensual de ventas INF-00000001, del 01/10/2026 al 31/10/2026. Lo encontrás adjunto y en la pantalla de informes.&quot;, una línea en blanco y &quot;-Gama&quot;. Adjunto: el PDF, con el nombre &quot;INF-00000001.pdf&quot;. |
| D-1102 | **Los avisos del sistema** (CU-54 paso 9 y excepción 8; respuesta del autor 801, 21/11/2026). Del sistema (sin usuario) y solo para el gerente. Si se generó y se envió: &quot;Informe mensual generado&quot;, con el detalle &quot;INF-00000001 (octubre 2026)&quot;. Si se generó pero el correo falló: &quot;Informe mensual sin enviar&quot;, con el detalle &quot;El informe INF-00000001 (octubre 2026) se guardó, pero no se pudo enviar por correo: consúltelo desde la pantalla de informes.&quot;, en lugar del anterior. El informe queda guardado y no se vuelve a enviar. |
| D-1103 | **Si falla la generación** (respuesta del autor 802, 21/11/2026). No queda nada guardado (D-1086), no se manda el correo, el error queda en el registro de errores del servidor y se avisa al gerente: &quot;Informe mensual no generado&quot;, con el detalle &quot;No se pudo generar el informe de octubre 2026: se intentará de nuevo la noche siguiente.&quot;. La noche siguiente, como el mes no tiene su automático, lo vuelve a intentar (D-1100). |
| D-1104 | **Dónde va** (respuesta del autor 804 a, 21/11/2026; consultada aparte por no estar documentada). La tarea `generar_informe_mensual(fecha=None)`, en `apps/informes/tasks.py` (nuevo), con el nombre `apps.informes.tasks.generar_informe_mensual`. Celery la llama sin datos y toma la fecha de hoy; la fecha se recibe solo para poder probarla, como `revisar_descuentos`. El correo y los avisos, en funciones internas del mismo archivo. En `CELERY_BEAT_SCHEDULE`, la entrada &quot;generar-informe-mensual&quot;, a las 00:10. |
| D-1105 | **Cómo se prueba** (respuesta del autor 805, 21/11/2026). Pruebas de integración de la tarea con una fecha fija; las fallas del correo y de la generación, simuladas; la programación, leyendo `CELERY_BEAT_SCHEDULE`. |

---

## 3. Casos de prueba

### 1. La tarea (D-1100 a D-1102)

#### CP-2011 — El informe del mes pasado, el día 1

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2011)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El informe del mes pasado, el día 1</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el día 1 la tarea genere el informe automático del mes pasado, lo mande por correo, con el PDF, al gerente y avise que se generó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea con los modelos de informes, ventas y usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1100, D-1101, D-1102, D-1104; CU-54 pasos 1 a 9; RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal; los correos quedan guardados en memoria; hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com); el empleado cajero1 (cajero1@gama.com). La categoría &quot;Herramientas&quot; con HER0190 &quot;Taladro percutor 650 W&quot;. Ventas de cajero1, guardadas directamente en la base: VTA-00000001, exitosa, del 15/09/2026 (HER0190 1 a 1.000,00, ganancia 200,00); VTA-00000002, exitosa, del 10/10/2026 (HER0190 2 a 1.500,00, ganancia 900,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026 a las 00:10, ejecutar la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se guarda INF-00000001, automático, sin usuario, creado el 01/11/2026 a las 00:10, del período 01/10/2026 al 31/10/2026, con su archivo, y con VTA-00000002. Se manda un solo correo, a gerente@gama.com, con el asunto &quot;Informe mensual de ventas — Octubre 2026&quot;, el cuerpo &quot;Se generó el informe mensual de ventas INF-00000001, del 01/10/2026 al 31/10/2026. Lo encontrás adjunto y en la pantalla de informes.&quot;, una línea en blanco y &quot;-Gama&quot;, y el adjunto &quot;INF-00000001.pdf&quot; (application/pdf), igual al archivo guardado. Hay un aviso del sistema, solo para el gerente: &quot;Informe mensual generado&quot;, &quot;INF-00000001 (octubre 2026)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2012 — Un solo automático por mes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2012)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un solo automático por mes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea no genere otro automático del mismo mes las noches siguientes, y que un informe manual que abarca ese mes no lo impida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea con los modelos de informes y ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1100, D-1048</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los de CP-2011.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2011, con el informe manual INF-00000001 de la gerente, del 01/09/2026 al 31/10/2026, generado el 31/10/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026 a las 00:10, ejecutar la tarea.</td></tr><tr><td>2</td><td>Ejecutarla otra vez el 01/11/2026 a las 00:15, el 02/11/2026 y el 15/11/2026.</td></tr><tr><td>3</td><td>El 01/12/2026, ejecutarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se genera INF-00000002, automático, de octubre (el manual no lo impide); un correo. Paso 2: no se genera nada más ni se manda otro correo. Paso 3: se genera INF-00000003, automático, de noviembre; hay dos automáticos, uno de octubre y uno de noviembre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2013 — El servidor apagado el día 1

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2013)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El servidor apagado el día 1</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la tarea no corrió el día 1, la primera noche en que corre genere el informe del último mes cerrado, y solo ese.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea con los modelos de informes y ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1100</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los de CP-2011.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2011, sin informes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 05/12/2026, ejecutar la tarea (no corrió ni el 01/11 ni el 01/12).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se genera un solo informe, INF-00000001, automático, de noviembre (del 01/11/2026 al 30/11/2026); el de octubre no se genera.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2014 — Un mes sin operaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2014)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un mes sin operaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el informe de un mes sin operaciones se genere y se envíe igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea con los modelos de informes y ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1100; CU-54 (secuencia alternativa)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los de CP-2011.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez, sin ventas ni reservas.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026, ejecutar la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se genera INF-00000001, automático, de octubre, sin ventas ni reservas; se manda el correo con el PDF y el aviso &quot;Informe mensual generado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Las fallas (D-1102, D-1103)

#### CP-2015 — Si falla el correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2015)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el correo falla el informe quede guardado, se avise que no se envió y no se vuelva a enviar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea con los modelos de informes, ventas y usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1101, D-1102; CU-54 (excepción 8)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los de CP-2011. En el paso 1, el envío del correo falla (simulado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2011.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026, ejecutar la tarea con el correo fallando.</td></tr><tr><td>2</td><td>El 02/11/2026, ejecutarla otra vez, con el correo funcionando.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: INF-00000001 queda guardado, con su archivo; no se mandó ningún correo; hay un aviso del sistema, solo para el gerente: &quot;Informe mensual sin enviar&quot;, &quot;El informe INF-00000001 (octubre 2026) se guardó, pero no se pudo enviar por correo: consúltelo desde la pantalla de informes.&quot;, y ningún &quot;Informe mensual generado&quot;. Paso 2: no se genera otro informe ni se manda el correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2016 — Si falla la generación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2016)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla la generación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si falla la generación no quede nada, no se mande el correo, se avise al gerente, y la noche siguiente se genere.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea con los modelos de informes y ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1103, D-1086</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los de CP-2011. En el paso 1, armar el PDF falla (simulado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2011.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026, ejecutar la tarea con el PDF fallando.</td></tr><tr><td>2</td><td>El 02/11/2026, ejecutarla otra vez, sin la falla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tarea termina sin error; no hay informes ni archivos; no se mandó ningún correo; hay un aviso del sistema, solo para el gerente: &quot;Informe mensual no generado&quot;, &quot;No se pudo generar el informe de octubre 2026: se intentará de nuevo la noche siguiente.&quot;. Paso 2: se genera INF-00000001, de octubre, se manda el correo y el aviso &quot;Informe mensual generado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. La programación (D-1104)

#### CP-2017 — La tarea programada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2017)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea programada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea esté programada todas las noches a las 00:10.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (configuración), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1104</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La configuración del proyecto.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer la programación de las tareas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La entrada &quot;generar-informe-mensual&quot; ejecuta &quot;apps.informes.tasks.generar_informe_mensual&quot; todos los días a las 00:10; la tarea está registrada en Celery con ese nombre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. El recorrido completo (D-1127)

#### CP-2038 — Recorrido completo de CU-54 Generar informe de ventas mensual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2038)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de CU-54 Generar informe de ventas mensual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-54 de principio a fin: al llegar el primer día del mes, el sistema genera el informe del mes pasado, se lo manda al gerente, lo notifica y el informe queda en la pantalla de informes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: tarea, modelos, correo y pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-54; RF-16; D-1100 a D-1102, D-1127</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal. Los correos quedan en memoria y hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Las ventas de octubre de 2026 de cajero1: VTA-00000001, exitosa, y VTA-00000002, anulada; las reservas de Juan Pérez: RVA-00000001, confirmada, y RVA-00000002, anulada. No hay informes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026 a las 00:10 corre la tarea del informe mensual.</td></tr><tr><td>2</td><td>La gerente abre la pantalla de informes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda INF-00000001, automático, de octubre de 2026, con su PDF y sus ventas y reservas; la gerente recibe el correo &quot;Informe mensual de ventas — Octubre 2026&quot; con el PDF adjunto (&quot;INF-00000001.pdf&quot;); se notifica &quot;Informe mensual generado&quot;. Paso 2: la lista tiene INF-00000001, &quot;Automático&quot;, &quot;Octubre 2026&quot;, 01/11/2026, 00:10, &quot;Sistema&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| CU-54 pasos 1 a 7: el informe del mes pasado (D-1100) | CP-2011, CP-2012, CP-2013 |
| CU-54 paso 8: el correo al gerente (D-1101) | CP-2011, CP-2015 |
| CU-54 paso 9: el aviso de la generación (D-1102) | CP-2011, CP-2014, CP-2016 |
| CU-54, secuencia alternativa: sin operaciones (D-1100) | CP-2014 |
| CU-54, excepción 8: falla el correo (D-1102) | CP-2015 |
| Si falla la generación (D-1103) | CP-2016 |
| La programación (D-1104) | CP-2017 |
| CU-54: el recorrido completo (D-1127) | CP-2038 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.12).

| Dónde | Cambio | Decisión |
|---|---|---|
| CU-54 (paso 1) | La tarea corre todas las noches y genera el informe del último mes cerrado si todavía no existe: el día 1 o, si el servidor estuvo apagado, la primera noche en que vuelve a correr. | D-1100 |
| CU-54 (excepciones) | Si falla la generación, no queda nada, se avisa al gerente y se vuelve a intentar la noche siguiente. | D-1103 |
