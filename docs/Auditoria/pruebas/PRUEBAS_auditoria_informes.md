# Pruebas — Los logs de informes y el cierre del paso 2

| | |
|---|---|
| **Módulo** | Auditoría (los logs de informes y el control de que cada operación tenga su log verificado) |
| **Alcance de esta versión** | Paso 2f del plan del módulo (respuestas 982 a 986): qué guarda el log de un informe (D-1177), dónde se registra y qué pasa si falla (D-1178), el reporte de auditoría (D-1179), la prueba de cierre del paso 2 (D-1180) y cómo se prueba (D-1181). RNF-01, RNF-03. |
| **Código de pruebas** | `apps/informes/tests/test_auditoria.py` y `apps/auditoria/tests/test_cobertura.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) (el mecanismo, D-1136 a D-1144), los documentos de los pasos 2b a 2e (D-1145 a D-1176), [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (la lista de las operaciones) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2135 y D-1177 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** El informe mensual y el informe a pedido dejan su log, con el informe como instancia posterior (D-1177); si el log falla, el informe no se guarda y se usa el aviso de falla que ya existe (D-1178); y cada operación de la lista tiene un caso que verifica su log (D-1180).
- **Cómo.** Como en los pasos anteriores (D-1181): las tareas de los informes llamadas directamente, con el reloj fijo, el correo de prueba de Django y las fallas del log simuladas; la prueba de cierre, leyendo la lista de las operaciones y las pruebas del proyecto.
- **Datos.** La gerente Gabriela Gómez y las ventas de octubre de 2026 de las pruebas de informes.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1177 | **Qué guarda el log de un informe** (RNF-01; respuesta del autor 982, 22/11/2026; con D-1137). &quot;Informe mensual generado&quot; (del sistema) e &quot;Informe de ventas generado&quot; (de quien lo pidió) no tienen instancia anterior; en la posterior, el informe: su código, quién lo pidió o si es automático, la fecha y hora de creación, el período y la ruta del archivo. No se guardan las ventas ni las reservas que incluye, ni su cantidad: cada venta tiene su propio log, y el informe guarda en la base con cuáles se armó. |
| D-1178 | **Dónde se registra y si falla** (respuesta del autor 983, 22/11/2026; con D-1136). El log se registra dentro de la transacción de la generación del informe: si falla, el informe no se guarda (tampoco su archivo) y se usa el manejo de la falla de la generación que ya existe: el mensual se vuelve a intentar la noche siguiente, con su aviso; el de la gerente se avisa en el sistema y por correo, para que lo vuelva a pedir. |
| D-1179 | **El reporte de auditoría** (respuesta del autor 984, 22/11/2026). El log de &quot;Reporte de auditoría generado&quot; se agrega en el paso 6 del plan, cuando se haga la generación del reporte. |
| D-1180 | **La prueba de cierre del paso 2** (respuesta del autor 985 a, 22/11/2026). Una prueba permanente con una tabla de cada operación de la lista y el caso que verifica su log; falla si falta una operación de la lista, si la tabla nombra una que no está o si un caso de la tabla no aparece en ninguna prueba del proyecto. Exige todas las operaciones de la lista: hasta que se hagan los pasos 3 (las cuatro de sesión) y 6 (el reporte de auditoría), falla por esas cinco, y se anota como una falla esperada en cada fase verde. |
| D-1181 | **Cómo se prueba** (respuesta del autor 986, 22/11/2026). Como en los pasos anteriores: `apps/informes/tests/test_auditoria.py` y `apps/auditoria/tests/test_cobertura.py`. La instancia del informe la arma `apps/informes/auditoria.py`. |

---

## 3. Casos de prueba

### 1. Los informes (D-1177, D-1178)

#### CP-2135 — El informe mensual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2135)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El informe mensual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del informe mensual que genera la tarea de cada noche.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1177, D-1178</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 01/11/2026 a las 00:10. El correo es el de prueba de Django.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Las ventas de octubre de 2026 de las pruebas de informes (VTA-00000001 y VTA-00000002).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea del informe mensual.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Informe mensual generado&quot;: Alta, Informes, del sistema, sin instancia anterior; en la posterior, el informe INF-00000001, automático, sin usuario, del 01/10/2026 al 31/10/2026, con su archivo informes/INF-00000001.pdf. El log no tiene las ventas ni su cantidad.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2136 — El informe a pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2136)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El informe a pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del informe que pide la gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1177, D-1178</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00. El correo es el de prueba de Django.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y las ventas de CP-2135.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea del informe a pedido de la gerente, de octubre de 2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Informe de ventas generado&quot;: Alta, Informes, de la gerente, sin instancia anterior; en la posterior, el informe INF-00000001, de la gerente, no automático, del 01/10/2026 al 31/10/2026, con su archivo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2137 — Si falla el log de un informe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2137)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log de un informe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de un informe no se puede guardar, el informe no quede y se use el aviso de la falla de la generación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tareas, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1178</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. El correo es el de prueba de Django. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y las ventas de CP-2135.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 01/11/2026 a las 00:10 corre la tarea del informe mensual.</td></tr><tr><td>2</td><td>Corre la tarea del informe a pedido de la gerente, de octubre de 2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos no queda ningún informe, ni su archivo, ni un log. Paso 1: se avisa &quot;Informe mensual no generado&quot;. Paso 2: se avisa &quot;Informe de ventas no generado&quot; y sale el correo a la gerente para que lo vuelva a pedir.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. El cierre del paso 2 (D-1180)

#### CP-2138 — Cada operación tiene un caso que verifica su log

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2138)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cada operación tiene un caso que verifica su log</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada operación de la lista tenga un caso que verifique su log, que la tabla no nombre operaciones que no están en la lista y que cada caso de la tabla exista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (la lista de las operaciones y las pruebas del proyecto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1180; D-1136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La lista de las operaciones (`OPERACIONES`, 72) y la tabla de la prueba, con el caso de cada operación (por ejemplo, &quot;Alta de categoría&quot;: CP-2058; &quot;Cierre de consulta&quot;: CP-2123).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Comparar las operaciones de la tabla con las de la lista.</td></tr><tr><td>2</td><td>Buscar cada caso de la tabla en las pruebas del proyecto.</td></tr><tr><td>3</td><td>Listar las operaciones de la lista que no tienen un caso.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La tabla tiene exactamente las operaciones de la lista; cada caso aparece en alguna prueba; ninguna operación queda sin caso. Hasta el paso 6, la prueba falla por la operación que todavía no tiene caso (&quot;Reporte de auditoría generado&quot;), y lo informa; las cuatro de sesión tienen el suyo desde el paso 3.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada (pasa desde el paso 6, IMPL-207)</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| RNF-01, RNF-03: los informes (D-1177, D-1178) | CP-2135 a CP-2137 |
| RNF-01: cada operación tiene su log verificado (D-1180) | CP-2138 |

---

## 5. Cambios a realizar en la documentación del TF

| Dónde | Cambio | Decisión |
|---|---|---|
| RNF-01 (condición de verificación) | La generación de un informe de ventas, automático o a pedido, genera una entrada en el log con el informe, sin las ventas que incluye. | D-1177 |
