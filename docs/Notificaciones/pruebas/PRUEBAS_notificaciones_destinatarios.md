# Pruebas — A quién le llega cada notificación

| | |
|---|---|
| **Módulo** | Notificaciones (los destinatarios) |
| **Alcance de esta versión** | Paso 3 del plan del módulo (respuestas 1119 a 1129): la tabla de destinatarios (D-1255), sus reglas (D-1256), quiénes son &quot;todos&quot; (D-1257), las fallas (D-1258), las operaciones que no se notifican (D-1259), la prueba de que ninguna operación queda fuera de la tabla (D-1260) y cómo se prueba (D-1261). La tabla, en la sección 4. CU-116, CU-117; RNF-10. |
| **Código de pruebas** | `apps/notificaciones/tests/test_destinatarios.py` |
| **Documentos relacionados** | [PRUEBAS_notificaciones_modelos.md](PRUEBAS_notificaciones_modelos.md) (los canales, D-1240 y D-1241), `docs/Clientes/pruebas/PRUEBAS_clientes_modelos.md` (el dato `solo_gerente`, D-463), `docs/Auditoria/pruebas/PRUEBAS_auditoria_proveedores_pedidos.md` (el anuncio de las fallas automáticas, D-1174) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2220 y D-1255 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Que, dada una operación, quién la hizo (un usuario o el sistema) y si salió bien, el sistema decida a quién le llega su notificación y por qué canal: cada regla de la tabla (D-1256), quiénes son &quot;todos&quot; (D-1257), las fallas (D-1258) y las operaciones sin notificación (D-1259); y que todas las operaciones que el sistema anuncia estén en la tabla (D-1260).
- **Cómo.** Pruebas de la función que decide los destinatarios, sobre la base de prueba con los usuarios guardados directamente, sin hacer las operaciones (D-1261). Las notificaciones se crean recién en el paso 4.
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - La gerente Gabriela Gómez (gerente@gama.com), activa.
  - Los empleados Martín Sosa (martin@gama.com) y Ana Ruiz (ana@gama.com), activos.
  - La empleada Lucía López (lucia@gama.com), dada de baja.
  - Pablo Díaz (pablo@gama.com), que se registró y espera la aprobación del gerente.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1255 | **La tabla de destinatarios** (respuesta del autor 1119, 23/11/2026). Cada operación que el sistema anuncia tiene una regla que dice a quién le llega su notificación. Las reglas están en un solo lugar del código, en el módulo de notificaciones, y en la sección 4 de este documento. El dato `solo_gerente` de los anuncios (D-463) queda reemplazado por la tabla: se quita de los anuncios en el paso 4, para que lo que llega a cada uno se decida en un solo lugar. |
| D-1256 | **Las reglas** (RNF-10, CU-116, CU-117; respuestas del autor 1122, 1124, 1128 y 1129, 23/11/2026). Cuando la operación sale bien, la notificación llega por el canal &quot;Personal&quot; a: **quien la hizo** (las operaciones de poca importancia); **quien la hizo y el gerente** (las que, por un permiso que el gerente puede darle a otro rol, puede hacer otro usuario, y el gerente debe conocer); **todos** (las importantes y las automáticas que no son administrativas); o **el gerente** (las administrativas). Además, toda notificación le llega al gerente por &quot;Gestión&quot; (D-1241). Si el gerente está entre los destinatarios, la recibe una vez por cada canal. Una operación de &quot;quien la hizo&quot; (o de &quot;quien la hizo y el gerente&quot;) que hace el sistema, sin usuario, le llega al gerente (por ejemplo, el catálogo que llega por correo, CU-117). |
| D-1257 | **Quiénes son &quot;todos&quot;** (respuesta del autor 1120, 23/11/2026). Los usuarios activos: no los dados de baja ni los registros que esperan la confirmación del correo o la aprobación del gerente. Un usuario que se crea o se reactiva después no recibe las notificaciones anteriores. |
| D-1258 | **Las fallas** (RNF-10, D-1174; respuesta del autor 1121 y su corrección, 23/11/2026). Una operación que falla no cambió nada, así que no se avisa a todos: si la hizo un usuario, la falla le llega a él por &quot;Personal&quot; (y al gerente por &quot;Gestión&quot;); si la hizo el sistema, le llega al gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Las fallas de las sesiones (al cerrar una sesión o al avisar una sesión vencida) y el bloqueo por intentos fallidos le llegan al gerente por los dos canales. |
| D-1259 | **Las operaciones que no se notifican** (respuestas del autor 1122, 1124 y 1127, 23/11/2026). Cuando salen bien, a nadie, ni al gerente por &quot;Gestión&quot; (una excepción a D-1241, porque serían ruido): el inicio y el cierre de sesión, la sesión vencida por inactividad, la respuesta de un proveedor a una consulta y el envío de las promociones a los clientes. De las promociones solo se notifica si falla el envío de algún correo (&quot;Clientes sin notificar&quot;, &quot;Correo no enviado&quot;). Si fallan, se notifican como las demás fallas (D-1258). |
| D-1260 | **Ninguna operación queda fuera de la tabla** (respuesta del autor 1125, 23/11/2026). Una prueba recorre todos los anuncios del código y falla si alguna operación no está en la tabla, o si la tabla tiene una que el sistema no anuncia, como la prueba de cobertura de auditoría. Así ninguna operación nueva queda sin destinatarios por olvido. |
| D-1261 | **Cómo se prueba** (respuesta del autor 1126, 23/11/2026). Pruebas de la función que, dada una operación, quién la hizo y si salió bien, devuelve los destinatarios con su canal, en `apps/notificaciones/tests/test_destinatarios.py`; y la prueba de cobertura (D-1260). |

---

## 3. Casos de prueba

### 1. Las reglas (D-1256, D-1257)

#### CP-2220 — Quien la hizo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2220)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quien la hizo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación de poca importancia le llegue solo a quien la hizo, y al gerente por &quot;Gestión&quot;; y, sin usuario, al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1241, D-1256; RNF-10, CU-116, CU-117</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Las operaciones &quot;Alta de producto&quot;, que salió bien, hecha por Martín y por la gerente; y &quot;Actualización de catálogo&quot;, que salió bien, hecha por el sistema (el catálogo que llega por correo).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios del alta de producto de Martín.</td></tr><tr><td>2</td><td>Pedir los del alta de producto de la gerente.</td></tr><tr><td>3</td><td>Pedir los de la actualización de catálogo del sistema.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Martín por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;. Paso 2: la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Paso 3: la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Nadie más.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2221 — Quien la hizo y el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2221)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quien la hizo y el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación de &quot;quien la hizo y el gerente&quot; les llegue a los dos, y una sola vez por canal cuando la hizo el gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1256</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Las operaciones &quot;Consulta de disponibilidad&quot;, hecha por Martín (con el permiso que le dio el gerente) y por la gerente; y &quot;Reposición no concretada&quot;, hecha por Ana. Todas salieron bien.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios de la consulta de Martín.</td></tr><tr><td>2</td><td>Pedir los de la consulta de la gerente.</td></tr><tr><td>3</td><td>Pedir los de la reposición no concretada de Ana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Martín por &quot;Personal&quot; y la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Paso 2: la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;, una vez cada uno. Paso 3: Ana por &quot;Personal&quot; y la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Nadie más.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2222 — Todos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2222)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Todos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación importante, o automática no administrativa, les llegue a todos los usuarios activos, y no a los dados de baja ni a los registros pendientes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencia)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1256, D-1257; RNF-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Las operaciones &quot;Pedido de mercancía&quot;, hecha por Martín, y &quot;Vencimiento de lotes&quot;, hecha por el sistema. Las dos salieron bien.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios del pedido de Martín.</td></tr><tr><td>2</td><td>Pedir los del vencimiento de lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos: Martín, Ana y la gerente por &quot;Personal&quot;, y la gerente por &quot;Gestión&quot;. Ni Lucía (dada de baja) ni Pablo (registro pendiente).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2223 — El gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2223)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación administrativa le llegue solo al gerente, por los dos canales, la haga él o el sistema.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1256; RNF-10, CU-117</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Las operaciones &quot;Alta de usuario&quot;, hecha por la gerente, e &quot;Informe mensual generado&quot;, hecha por el sistema. Las dos salieron bien.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios del alta de usuario.</td></tr><tr><td>2</td><td>Pedir los del informe mensual.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos: la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Nadie más.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2319 — El pago sin registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2319)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago sin registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Pago sin registrar&quot; les llegue al cajero que creó la orden y al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1256; D-1325 (en PRUEBAS_ventas_modelos.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. La operación &quot;Pago sin registrar&quot;, hecha por Ana (el cajero que creó la orden), que salió bien.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir sus destinatarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ana por &quot;Personal&quot; y la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Nadie más.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Las fallas y las operaciones sin notificación (D-1258, D-1259)

#### CP-2224 — Las operaciones que no se notifican

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2224)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las operaciones que no se notifican</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, cuando salen bien, las operaciones sin notificación no le lleguen a nadie, ni al gerente por &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1259</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Las operaciones, todas exitosas: &quot;Inicio de sesión&quot; y &quot;Cierre de sesión&quot; de Martín; &quot;Sesión vencida&quot;, &quot;Respuesta de consulta&quot; y &quot;Notificación de promoción&quot;, del sistema.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios de cada operación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ninguna tiene destinatarios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2225 — Las fallas de un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2225)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las fallas de un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la falla de una operación hecha por un usuario le llegue a él y al gerente por &quot;Gestión&quot;, aunque la operación sea de las que van a todos o al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1258; RNF-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Las operaciones, que fallaron: &quot;Pedido de mercancía&quot; y &quot;Alta de producto&quot;, de Martín; &quot;Consulta de disponibilidad&quot;, de Ana; &quot;Modificación de fórmula de cálculo&quot;, de la gerente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios de cada falla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las de Martín: Martín por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;. La de Ana: Ana por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;. La de la gerente: la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Nadie más.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2226 — Las fallas del sistema y de las sesiones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2226)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las fallas del sistema y de las sesiones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las fallas de las operaciones del sistema, las de las sesiones y el bloqueo por intentos le lleguen al gerente por los dos canales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1258, D-1259; D-1174</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Las operaciones: &quot;Vencimiento de lotes&quot;, &quot;Respuesta de consulta&quot; y &quot;Sesión vencida&quot;, del sistema, que fallaron; &quot;Cierre de sesión&quot; de Martín, que falló; e &quot;Inicio de sesión bloqueado&quot;, del sistema, que salió bien.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios de cada una.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada una: la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Nadie más (tampoco Martín, en el cierre de sesión).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. La tabla completa (D-1255, D-1260)

#### CP-2227 — Ninguna operación fuera de la tabla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2227)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ninguna operación fuera de la tabla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que todas las operaciones que el sistema anuncia estén en la tabla, con la regla de la sección 4, y que la tabla no tenga operaciones que el sistema no anuncia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja blanca</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1255, D-1260</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El código del sistema y la tabla de la sección 4.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar en el código todas las operaciones que se anuncian.</td></tr><tr><td>2</td><td>Comparar con la tabla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las mismas operaciones, cada una con la regla de la sección 4.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. La tabla de destinatarios

Cuando la operación sale bien. Las fallas, según D-1258. En todas, salvo &quot;nadie&quot;, además el gerente por &quot;Gestión&quot;.

| Módulo | Operación | Regla |
|---|---|---|
| Inventario | Alta de categoría, Alta de marca, Alta de modelo, Alta de tamaño | Quien la hizo |
| Inventario | Baja de categoría, Baja de marca, Baja de modelo, Baja de tamaño | Quien la hizo |
| Inventario | Alta de producto, Modificación de producto, Baja de producto | Quien la hizo |
| Inventario | Fraccionamiento de producto | Quien la hizo |
| Inventario | Modificación de umbral mínimo | Quien la hizo |
| Inventario | Carga de lotes, Modificación de lotes | Quien la hizo |
| Inventario | Modificación de fórmula de cálculo | Todos |
| Inventario | Vencimiento de lotes | Todos |
| Descuentos | Alta, Modificación y Baja de descuento por expiración | Quien la hizo |
| Descuentos | Alta, Modificación y Baja de descuento por plazo | Quien la hizo |
| Descuentos | Activación de descuento por plazo, Desactivación de descuento por plazo | Todos |
| Descuentos | Inicio de descuento por expiración, Fin de descuento por expiración | Todos |
| Descuentos | Inicio de descuento por plazo, Fin de descuento por plazo | Todos |
| Ventas | Registro de venta | Quien la hizo |
| Ventas | Anulación de venta | Quien la hizo |
| Ventas | Confirmación de reserva, Cancelación de reserva | Quien la hizo |
| Ventas | Cancelación automática de reserva | Todos |
| Ventas | Pago sin registrar | Quien la hizo (el cajero que creó la orden) y el gerente |
| Clientes | Alta, Modificación, Baja y Reactivación de cliente | Quien la hizo |
| Clientes | Nueva reserva | Todos |
| Clientes | Notificación de promoción | Nadie |
| Clientes | Clientes sin notificar, Correo no enviado | Gerente |
| Usuarios | Inicio de sesión, Cierre de sesión, Sesión vencida | Nadie |
| Usuarios | Inicio de sesión bloqueado | Gerente |
| Usuarios | Solicitud de registro, Vencimiento de registro | Gerente |
| Usuarios | Alta de usuario, Rechazo de registro, Modificación de roles, Baja de usuario, Reactivación de usuario | Gerente |
| Usuarios | Modificación de usuario, Vinculación con Google | Quien la hizo |
| Roles | Alta de rol, Modificación de rol, Baja de rol | Gerente |
| Proveedores | Alta de proveedor, Modificación de proveedor, Baja de proveedor | Quien la hizo |
| Proveedores | Actualización de catálogo, Modificación manual de catálogo | Quien la hizo (la actualización por correo, sin usuario: el gerente) |
| Proveedores | Catálogo rechazado, Catálogo con observaciones | Gerente |
| Proveedores | Consulta de disponibilidad, Consulta finalizada | Quien la hizo y el gerente |
| Proveedores | Respuesta de consulta | Nadie |
| Proveedores | Respuestas de consulta listas, Cierre de consulta, Reposición automática | Gerente |
| Proveedores | Correos de consulta no enviados | Gerente |
| Proveedores | Aplicación de precio de compra | Todos |
| Pedidos | Pedido de mercancía, Pedido de reposición automática | Todos |
| Pedidos | Llegada de pedido, Rechazo de pedido | Todos |
| Pedidos | Reposición no concretada | Quien la hizo y el gerente |
| Informes | Informe mensual generado, Informe mensual no generado, Informe mensual sin enviar | Gerente |
| Informes | Informe de ventas generado, Informe de ventas no generado, Informe de ventas sin enviar | Gerente |
| Auditoría | Reporte de auditoría generado, Reporte de auditoría no generado, Reporte de auditoría sin enviar | Gerente |
