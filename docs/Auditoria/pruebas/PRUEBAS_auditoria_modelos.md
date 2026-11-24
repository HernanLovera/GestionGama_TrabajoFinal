# Pruebas — Modelo del módulo de Auditoría

| | |
|---|---|
| **Módulo** | Auditoría (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (respuesta 878): la aplicación y los modelos del log (`LogAuditoria`), del reporte (`ReporteAuditoria`) y de sus vínculos (`LogReporte`), con sus reglas (D-1128 a D-1130, D-1133); que nada se modifique ni se borre (D-1131); la limpieza (D-1132); desde cuándo hay logs (D-1134) y cómo se prueba (D-1135). RNF-01 a RNF-03. |
| **Código de pruebas** | `apps/auditoria/tests/test_models.py` y `apps/auditoria/tests/conftest.py` |
| **Documentos relacionados** | [PRUEBAS_informes_modelos.md](../../Informes/pruebas/PRUEBAS_informes_modelos.md) (el modelo del informe, que el del reporte sigue) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2042 y D-1128 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Guardar logs de cada tipo, con y sin usuario (D-1129, D-1130); sus reglas (D-1129); que un log siga igual si se borra el usuario (D-1130); que un log no se modifique ni se borre, por el modelo, en lote ni con SQL directo (D-1131); el reporte con sus logs y sus reglas (D-1133), y que tampoco se modifique ni se borre (D-1131).
- **Cómo.** Pruebas del modelo sobre la base de prueba, con los logs y los reportes guardados directamente; los archivos, en una carpeta temporal (D-1135).
- **Datos.** La gerente Gabriela Gómez (gerente@gama.com) y el empleado cajero1; operaciones de inventario y de usuarios con artículos de ferretería (TOR001 &quot;Caja de tornillos 6x40&quot;).

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1128 | **La aplicación y los modelos** (respuestas del autor 878, 880 y 881, 22/11/2026). Una aplicación nueva, `auditoria` (`apps/auditoria`); la agrega a `INSTALLED_APPS` Claude, por única vez a pedido del autor. Tres modelos, como el modelo relacional: `LogAuditoria` (`log_auditoria`), `ReporteAuditoria` (`reporte_auditoria`) y `LogReporte` (`log_reporte`, los logs que incluye cada reporte). Lo que no está en el modelo relacional se agrega (respuesta 881): cambios al TF, en la sección 5. |
| D-1129 | **El log** (RNF-01, RNF-03, CU-63; respuestas del autor 881 y 888, 22/11/2026). Cada log tiene: su **número** (el id de la base, que es por el que se busca en el CU-67); la **fecha y hora**, en un solo campo; el **tipo de operación**, uno de cinco: &quot;Alta&quot;, &quot;Baja&quot;, &quot;Modificación&quot;, &quot;Inicio de sesión&quot; y &quot;Cierre de sesión&quot; (las consultas no se registran: no cambian nada del sistema; respuesta del autor del 22/11/2026); la **operación**, el nombre concreto (&quot;Alta de producto&quot;, &quot;Anulación de venta&quot;), uno de los de la sección 6, con el tipo que allí se indica; el **módulo afectado**: &quot;Inventario&quot;, &quot;Descuentos&quot;, &quot;Ventas&quot;, &quot;Clientes&quot;, &quot;Usuarios&quot;, &quot;Roles&quot;, &quot;Proveedores&quot;, &quot;Pedidos&quot;, &quot;Informes&quot; o &quot;Auditoría&quot; (los inicios y cierres de sesión son de &quot;Usuarios&quot;); el **usuario** (D-1130); y la **instancia anterior** y la **instancia posterior** a la operación, cada una con los campos y sus valores (en la base, JSON), que pueden faltar (un alta no tiene anterior; un inicio de sesión, ninguna). Qué guarda cada operación en sus instancias se decide en el paso 2. El modelo controla el tipo y el módulo, que se muestran con su nombre completo, con tildes (&quot;Modificación&quot;, &quot;Inicio de sesión&quot;, &quot;Auditoría&quot;; respuesta del autor 894); la operación debe estar completa. Los avisos que no cambian ningún dato (fallas de correo, catálogos rechazados, informes sin enviar o no generados, etc.) no son logs: siguen siendo solo notificaciones (respuesta 888). |
| D-1130 | **El usuario del log** (respuestas del autor 882 a, 22/11/2026). El log guarda una referencia al usuario, **sin restricción en la base** (no impide borrar al usuario ni lo modifica si se borra), para el filtro por usuario (CU-66), y su nombre y apellido **como eran en ese momento** (&quot;Gabriela Gómez&quot;, hasta 101 caracteres), que es lo que se muestra. Sin usuario, el log es del sistema (las tareas automáticas y lo que hacen los clientes, los proveedores o quien se registra, sin sesión), y su nombre es &quot;Sistema&quot;. Los usuarios del sistema no se borran (se dan de baja); si un script de desarrollo borra uno, el log queda con su número y su nombre, sin cambios (PostgreSQL no reutiliza los números). |
| D-1131 | **Nada se modifica ni se borra** (RNF-01 a RNF-03; respuesta del autor 883 a, 22/11/2026). Ni los logs, ni los reportes, ni sus vínculos. **En la aplicación:** el modelo rechaza guardar cambios de uno ya guardado y borrarlo, también en lote (actualizar o borrar varios a la vez), con el error &quot;Los registros de auditoría no se modifican ni se borran.&quot;. **En la base:** una regla de PostgreSQL rechaza todo `UPDATE` y todo `DELETE` sobre las tres tablas, aunque se intente desde la consola o con un script; va en la migración. La regla no bloquea `TRUNCATE` (vaciar la tabla entera, que solo puede hacer el dueño de la base): lo usan las pruebas del proyecto que trabajan sin transacción, al terminar cada una. |
| D-1132 | **La limpieza conserva los logs** (respuesta del autor 884 a, 22/11/2026). Limpiar la base (los `--limpiar` de los comandos y el script de la limpieza) nunca borra logs ni reportes: el historial queda. Los comandos y el script se adaptan en el paso 8. |
| D-1133 | **El reporte** (RNF-02, CU-60, CO-70; respuesta del autor 885, 22/11/2026). Cada reporte tiene: el **código** &quot;RPA-00000001&quot; (&quot;RPA-&quot; y ocho dígitos; lo genera el sistema en el paso 6, como el de los informes); la **fecha y hora de creación**, en un solo campo; el **usuario** que lo generó (siempre el gerente: no hay reporte automático), una referencia que impide borrarlo, como en los informes; el **rango**, desde y hasta (fechas, la primera no posterior a la segunda); el **archivo**, `reportes/RPA-00000001.pdf` (en la carpeta de los archivos del sistema, como los informes); y **los logs que incluye** (`LogReporte`, un vínculo por log). El modelo controla el formato del código, el orden del rango y que tenga archivo; la base, también (como en los informes, D-1048). |
| D-1134 | **Desde cuándo hay logs** (respuesta del autor 886, 22/11/2026). Desde que se instala el módulo: lo anterior no se reconstruye. |
| D-1135 | **Cómo se prueba el modelo** (respuesta del autor 887, 22/11/2026). Como el de informes (D-1051): pruebas del modelo sobre la base de prueba, con los logs y los reportes guardados directamente y los archivos en una carpeta temporal; para la regla de la base, se intenta modificar y borrar con SQL directo. |

---

## 3. Casos de prueba

### 1. El log (D-1129, D-1130)

#### CP-2042 — Guardar logs

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2042)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guardar logs</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se guarden logs de distintos tipos, con usuario y del sistema, con sus instancias o sin ellas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1129, D-1130; RNF-01, RNF-03</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Los logs: &quot;Alta de producto&quot; (Alta, Inventario), de la gerente, el 22/11/2026 a las 10:00, sin instancia anterior y con la posterior el producto TOR001 &quot;Caja de tornillos 6x40&quot; con todos sus datos, como los guarda el alta (código, nombre, modelo, marca, categoría, tamaño, tipo de medición, precio de venta 2240.00, stock 40.00, estado &quot;Stock ideal&quot;, precio de compra, unidades por paquete, umbral mínimo 10, etc.); &quot;Modificación de umbral mínimo&quot; (Modificación, Inventario), de la gerente, con el producto TOR001 antes (umbral mínimo 10, &quot;Stock ideal&quot;) y después (umbral mínimo 50, &quot;Stock bajo&quot;); &quot;Inicio de sesión&quot; (Inicio de sesión, Usuarios), de la gerente, con la sesión (método &quot;Correo y contraseña&quot;, dispositivo 192.168.100.20); &quot;Vencimiento de lotes&quot; (Baja, Inventario), del sistema, con el producto LAT004 &quot;Latex interior 4 L&quot; antes (stock 30.00, lotes de 10 y 20 unidades) y después (stock 20.00, el lote de 20). Cada instancia, con la forma que guarda la operación (respuesta 1187, 24/11/2026).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar los cuatro logs y leerlos de nuevo de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro quedan guardados, numerados en orden, con su fecha y hora, tipo, operación, módulo e instancias como se guardaron. Los tres primeros tienen la referencia a la gerente y el nombre &quot;Gabriela Gómez&quot;; el del sistema, sin usuario y con el nombre &quot;Sistema&quot;. Los tipos y los módulos se muestran con su nombre completo (por ejemplo, &quot;Modificación&quot;, &quot;Inicio de sesión&quot; y &quot;Auditoría&quot;, no sin tildes).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2043 — Las reglas del log

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2043)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las reglas del log</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el modelo y la base rechacen un tipo o un módulo que no existen, la operación vacía y un log sin usuario cuyo nombre no es &quot;Sistema&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencia)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1129, D-1130</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Un log válido de &quot;Alta de producto&quot; como el de CP-2042, con cada cambio por separado: el tipo &quot;Consulta&quot;; el módulo &quot;Contabilidad&quot;; la operación vacía; sin usuario y con el nombre &quot;Gabriela Gómez&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar cada log con el modelo.</td></tr><tr><td>2</td><td>Guardar cada uno directamente en la base, sin validarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada uno da su error en el campo que corresponde. Paso 2: la base rechaza cada uno y no queda ningún log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2044 — El log de un usuario que se borra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2044)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El log de un usuario que se borra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que borrar a un usuario (solo lo hacen los scripts de desarrollo) no esté impedido por sus logs ni los cambie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1130, D-1131</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado cajero1 (Ana Prueba), con su log &quot;Inicio de sesión&quot; y su sesión (método &quot;Correo y contraseña&quot;, dispositivo 192.168.100.20), como lo guarda el inicio de sesión (respuesta 1187).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar al empleado y leer el log de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El empleado se borra. El log sigue igual: con el número del empleado y el nombre &quot;Ana Prueba&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. El reporte (D-1133)

#### CP-2045 — Guardar un reporte con sus logs

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2045)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guardar un reporte con sus logs</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se guarde un reporte con sus datos y los logs que incluye.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1133; RNF-02, CO-70</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y los cuatro logs de CP-2042. RPA-00000001, de la gerente, creado el 22/11/2026 a las 11:00, del 22/11/2026 al 22/11/2026, con el archivo reportes/RPA-00000001.pdf.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar el reporte, vincularle los cuatro logs y leerlo de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RPA-00000001 queda guardado con sus datos y los cuatro logs; cada log sabe en qué reportes está.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2046 — Las reglas del reporte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2046)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las reglas del reporte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el modelo y la base rechacen un código con otro formato, un rango invertido, un reporte sin archivo, un código repetido y el mismo log dos veces en un reporte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencia y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1133</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Un reporte válido como el de CP-2045, con cada cambio por separado: el código &quot;RPA-1&quot;; el código &quot;INF-00000001&quot;; desde el 23/11/2026 hasta el 22/11/2026; sin archivo. Además: un segundo RPA-00000001; el mismo log vinculado dos veces. Válido en el límite: desde y hasta el mismo día.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar cada reporte con el modelo.</td></tr><tr><td>2</td><td>Guardar cada uno directamente en la base, sin validarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada uno da su error en el campo que corresponde; el de un solo día es válido. Paso 2: la base rechaza cada uno; el de un solo día se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Nada se modifica ni se borra (D-1131)

#### CP-2047 — Un log no se modifica ni se borra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2047)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un log no se modifica ni se borra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un log guardado no se pueda modificar ni borrar, ni por el modelo, ni en lote, ni con SQL directo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1131; RNF-01, RNF-03</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log &quot;Alta de producto&quot; de CP-2042.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiarle la operación y guardarlo; borrarlo.</td></tr><tr><td>2</td><td>Actualizar y borrar todos los logs de una vez.</td></tr><tr><td>3</td><td>Con SQL directo, cambiarle la operación y borrarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: el error &quot;Los registros de auditoría no se modifican ni se borran.&quot;. Paso 3: la base rechaza las dos sentencias. En todos los casos el log sigue igual.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2048 — Un reporte y sus vínculos no se modifican ni se borran

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2048)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un reporte y sus vínculos no se modifican ni se borran</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un reporte guardado y sus vínculos con los logs no se puedan modificar ni borrar, ni por el modelo, ni en lote, ni con SQL directo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1131; RNF-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">RPA-00000001 de CP-2045, con sus cuatro logs.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiarle el rango y guardarlo; borrarlo; borrar uno de sus vínculos.</td></tr><tr><td>2</td><td>Actualizar y borrar todos los reportes y todos los vínculos de una vez.</td></tr><tr><td>3</td><td>Con SQL directo, cambiarle el rango, borrarlo y borrar un vínculo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: el error &quot;Los registros de auditoría no se modifican ni se borran.&quot;. Paso 3: la base rechaza las sentencias. El reporte sigue igual, con sus cuatro logs.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| Modelo relacional (`log_auditoria`), RNF-01, RNF-03, CU-63 (D-1128, D-1129) | CP-2042, CP-2043 |
| El usuario del log (D-1130) | CP-2042, CP-2043, CP-2044 |
| Modelo relacional (`reporte_auditoria`, `log_reporte`), RNF-02, CO-70 (D-1128, D-1133) | CP-2045, CP-2046 |
| RNF-01 a RNF-03: nada se modifica ni se borra (D-1131) | CP-2047, CP-2048 |
| La limpieza conserva los logs (D-1132) | En el paso 8 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (secciones 1.1 y 1.13).

| Dónde | Cambio | Decisión |
|---|---|---|
| Modelo relacional (`log_auditoria`) | `fecha` y `hora` pasan a `fecha_hora` (fecha y hora). Se agregan `operacion` (varchar 100, not null: el nombre concreto), `modulo` (varchar, not null) e `id_usuario` (referencia a `Usuario`, sin restricción; vacía en los del sistema). `usuario_participante` pasa a guardar el nombre y apellido del usuario en ese momento (varchar 101, not null; &quot;Sistema&quot; sin usuario). `instancia_pre_op` e `instancia_post_op` pasan a JSON (los campos y sus valores). | D-1129, D-1130 |
| Modelo relacional (`reporte_auditoria`) | `fecha_creacion` y `hora_creacion` pasan a `fecha_hora_creacion`. Se agregan `id_usuario` (referencia a `Usuario`, not null), `periodo_desde` y `periodo_hasta` (date, not null). `archivo`, not null. | D-1133 |
| CU-64 y RNF-01 (condición de verificación) | Las consultas no se registran en los logs (no cambian nada del sistema): los tipos de operación son &quot;Alta&quot;, &quot;Baja&quot;, &quot;Modificación&quot;, &quot;Inicio de sesión&quot; y &quot;Cierre de sesión&quot;. | D-1129 |
| RNF-01 | Los logs ni los reportes se pueden modificar ni borrar, tampoco directamente en la base (una regla de la base lo impide). | D-1131 |

---

## 6. Las operaciones (D-1129)

La operación de cada log es una de estas, con el tipo y el módulo que se indican (respuestas 881 y 888). El inicio y el fin de los descuentos por plazo salieron de la lista (D-1146, respuesta 914), y también el vencimiento de las órdenes de pago y la notificación de promociones (D-1152, respuestas 929 a 938); se agregó el cierre automático de una consulta (D-1170, respuesta 971). &quot;Sistema&quot;: sin usuario (D-1130).

| Módulo | Operación | Tipo | Quién |
|---|---|---|---|
| Inventario | Alta de categoría, Alta de marca, Alta de modelo, Alta de tamaño | Alta | usuario |
| Inventario | Baja de categoría, Baja de marca, Baja de modelo, Baja de tamaño | Baja | usuario |
| Inventario | Alta de producto | Alta | usuario |
| Inventario | Modificación de producto | Modificación | usuario |
| Inventario | Baja de producto | Baja | usuario |
| Inventario | Fraccionamiento de producto | Modificación | usuario |
| Inventario | Modificación de umbral mínimo | Modificación | usuario |
| Inventario | Carga de lotes | Alta | usuario |
| Inventario | Modificación de lotes | Modificación | usuario |
| Inventario | Vencimiento de lotes | Baja | Sistema |
| Inventario | Modificación de fórmula de cálculo | Modificación | usuario |
| Descuentos | Alta de descuento por plazo, Alta de descuento por expiración | Alta | usuario |
| Descuentos | Modificación de descuento por plazo, Modificación de descuento por expiración | Modificación | usuario |
| Descuentos | Baja de descuento por plazo, Baja de descuento por expiración | Baja | usuario |
| Descuentos | Activación de descuento por plazo, Desactivación de descuento por plazo | Modificación | usuario |
| Descuentos | Inicio de descuento por expiración, Fin de descuento por expiración | Modificación | Sistema |
| Ventas | Registro de venta | Alta | usuario |
| Ventas | Anulación de venta | Modificación | usuario |
| Ventas | Confirmación de reserva | Modificación | usuario |
| Ventas | Cancelación de reserva | Modificación | usuario |
| Ventas | Cancelación automática de reserva | Modificación | Sistema |
| Clientes | Alta de cliente | Alta | usuario |
| Clientes | Modificación de cliente | Modificación | usuario |
| Clientes | Baja de cliente | Baja | usuario |
| Clientes | Reactivación de cliente | Modificación | usuario |
| Clientes | Nueva reserva (la hace el cliente desde el enlace del correo) | Alta | Sistema |
| Usuarios | Solicitud de registro | Alta | Sistema |
| Usuarios | Confirmación de correo | Modificación | Sistema |
| Usuarios | Alta de usuario (aprobar el registro) | Alta | gerente |
| Usuarios | Rechazo de registro | Baja | gerente |
| Usuarios | Vencimiento de registro | Modificación | Sistema |
| Usuarios | Modificación de usuario, Modificación de roles | Modificación | gerente o el propio usuario (Mi cuenta) |
| Usuarios | Baja de usuario | Baja | gerente |
| Usuarios | Reactivación de usuario | Modificación | gerente |
| Usuarios | Vinculación con Google | Modificación | usuario |
| Usuarios | Inicio de sesión | Inicio de sesión | usuario |
| Usuarios | Inicio de sesión bloqueado | Inicio de sesión | Sistema |
| Usuarios | Cierre de sesión | Cierre de sesión | usuario |
| Usuarios | Sesión vencida | Cierre de sesión | Sistema |
| Roles | Alta de rol | Alta | gerente |
| Roles | Modificación de rol | Modificación | gerente |
| Roles | Baja de rol | Baja | gerente |
| Proveedores | Alta de proveedor | Alta | usuario |
| Proveedores | Modificación de proveedor | Modificación | usuario |
| Proveedores | Baja de proveedor | Baja | usuario |
| Proveedores | Actualización de catálogo | Modificación | usuario, o Sistema si llega por correo |
| Proveedores | Modificación manual de catálogo | Modificación | usuario |
| Proveedores | Aplicación de precio de compra | Modificación | usuario |
| Proveedores | Consulta de disponibilidad | Alta | usuario |
| Proveedores | Reposición automática | Alta | Sistema |
| Proveedores | Respuesta de consulta (la carga el proveedor desde el enlace) | Modificación | Sistema |
| Proveedores | Cierre de consulta (al responder el último proveedor o al pasar el plazo) | Modificación | Sistema |
| Proveedores | Consulta finalizada | Modificación | usuario |
| Pedidos | Pedido de mercancía | Alta | usuario |
| Pedidos | Pedido de reposición automática | Alta | Sistema |
| Pedidos | Llegada de pedido | Modificación | usuario |
| Pedidos | Rechazo de pedido | Modificación | usuario |
| Informes | Informe mensual generado | Alta | Sistema |
| Informes | Informe de ventas generado | Alta | gerente |
| Auditoría | Reporte de auditoría generado | Alta | gerente |
