# Pruebas — Modelo del módulo de Notificaciones

| | |
|---|---|
| **Módulo** | Notificaciones (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (respuesta 1083): la aplicación y los modelos de la notificación (`Notificacion`) y de sus destinatarios (`UsuarioNotificacion`), con sus reglas (D-1238 a D-1241); que se borren solas al mes (D-1242) y cómo se prueba (D-1243). CU-116 a CU-118, RNF-10. |
| **Código de pruebas** | `apps/notificaciones/tests/test_models.py` y `apps/notificaciones/tests/conftest.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_modelos.md](../../Auditoria/pruebas/PRUEBAS_auditoria_modelos.md) (el modelo del log, que la notificación sigue para el usuario) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2200 y D-1238 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Guardar notificaciones, con usuario y del sistema, y sus destinatarios (D-1239, D-1240); sus reglas (D-1239, D-1240); que cada destinatario la lea por su cuenta (D-1240); el canal "Gestión" del gerente (D-1241); y que, cuando el sistema las borra, se borren con sus destinatarios, sin que borrar un usuario cambie lo que la notificación dice (D-1242).
- **Cómo.** Pruebas del modelo sobre la base de prueba, con las notificaciones guardadas directamente (D-1243).
- **Datos.** La gerente Gabriela Gómez (gerente@gama.com) y los empleados cajero1 y cajero2; operaciones de inventario con artículos de ferretería (TOR001 &quot;Caja de tornillos 6x40&quot;).

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1238 | **La aplicación y los modelos** (respuestas del autor 1083 y 1084, 23/11/2026). Una aplicación nueva, `notificaciones` (`apps/notificaciones`); la crea y la agrega a `INSTALLED_APPS` Claude, a pedido del autor. Dos modelos, como el modelo relacional: `Notificacion` (`notificacion`) y `UsuarioNotificacion` (`usuario_notificacion`, a quién le llega cada una). Lo que no está en el modelo relacional se agrega: cambios al TF, en la sección 1.14 de los cambios pendientes. |
| D-1239 | **La notificación** (CU-116, CU-117; respuesta del autor 1085, 23/11/2026). Cada notificación tiene: el **mensaje**, el texto que se muestra (hasta 4000 caracteres, como el modelo relacional; cómo se arma se decide en el paso 4); la **operación**, el nombre concreto (&quot;Alta de producto&quot;, hasta 200 caracteres, por si hace falta un nombre más largo que los del log; respuesta del autor del 23/11/2026); el **usuario** que la causó (D-1129 y D-1130: una referencia sin restricción en la base y su nombre y apellido como eran en ese momento, hasta 101 caracteres; sin usuario, la causó el sistema y su nombre es &quot;Sistema&quot;); si la operación **salió bien**; y la **fecha y hora**, en un solo campo. El modelo y la base controlan que el mensaje y la operación no estén vacíos y que una notificación sin usuario sea de &quot;Sistema&quot;. Una falla no se muestra distinta: es una notificación más (respuesta 1085). |
| D-1240 | **Los destinatarios** (CU-116 a CU-118, RNF-10; respuestas del autor 1086 y 1087 a, 23/11/2026). Cada destinatario es un vínculo entre una notificación y un usuario, con el **canal** por el que la recibe, &quot;Personal&quot; o &quot;Gestión&quot; (D-1241), y si la **leyó** (al guardarse, no leída). Cada usuario la lee por su cuenta: que uno la lea no cambia la de los demás. Una notificación llega una sola vez a cada usuario por cada canal; el modelo y la base lo controlan, y también que el canal sea uno de los dos. |
| D-1241 | **La pestaña &quot;Gestión&quot; del gerente** (RNF-10, CU-118; respuestas del autor 1087 a y 1088, 23/11/2026). Toda notificación le llega además al gerente por el canal &quot;Gestión&quot;, separado de sus notificaciones personales y con su propio &quot;leída / no leída&quot;; si la notificación es también para él, la recibe por los dos canales. La pestaña se llama &quot;Gestión&quot;, como el panel, y no &quot;Auditoría&quot;, como RNF-10: cambio al TF. A quién le llega cada notificación se decide en el paso 3. |
| D-1242 | **Las notificaciones se borran solas al mes** (respuesta del autor 1089 y su aclaración, 23/11/2026). No son registros de auditoría (la constancia es el log, D-1131), pero nadie las borra a mano: el sistema borra cada una un mes después de recibida (cómo, en el paso 6). **Nota (D-1273, 23/11/2026):** un mes son 30 días. Borrar una notificación borra sus destinatarios, y borrar un usuario borra los suyos, sin cambiar la notificación ni el nombre de quien la causó. |
| D-1243 | **Cómo se prueba el modelo** (respuesta del autor 1090, 23/11/2026). Como el de auditoría (D-1135): pruebas del modelo sobre la base de prueba, con las notificaciones guardadas directamente; para las reglas de la base, se guarda sin validar. |

---

## 3. Casos de prueba

### 1. La notificación (D-1239)

#### CP-2200 — Guardar notificaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2200)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guardar notificaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se guarden notificaciones de un usuario y del sistema, que salieron bien o fallaron.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1238, D-1239; CU-116, CU-117</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado cajero1 (Ana Prueba). Las notificaciones: &quot;Alta de producto&quot;, de cajero1, el 23/11/2026 a las 10:00, con el mensaje &quot;Ana Prueba dio de alta el producto TOR001 &quot;Caja de tornillos 6x40&quot;.&quot;, que salió bien; &quot;Modificación de producto&quot;, de cajero1, con el mensaje &quot;No se pudo modificar el producto TOR001 &quot;Caja de tornillos 6x40&quot;.&quot;, que falló; &quot;Vencimiento de lotes&quot;, del sistema, con el mensaje &quot;Se dieron de baja 2 lotes vencidos.&quot;, que salió bien.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar las tres notificaciones y leerlas de nuevo de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las tres quedan guardadas con su mensaje, operación, fecha y hora y si salieron bien, como se guardaron. Las dos primeras tienen la referencia a cajero1 y el nombre &quot;Ana Prueba&quot;; la del sistema, sin usuario y con el nombre &quot;Sistema&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2201 — Las reglas de la notificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2201)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las reglas de la notificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el modelo y la base rechacen el mensaje vacío, la operación vacía y una notificación sin usuario cuyo nombre no es &quot;Sistema&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencia)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1239</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Una notificación válida de &quot;Alta de producto&quot; como la primera de CP-2200, con cada cambio por separado: el mensaje vacío; la operación vacía; sin usuario y con el nombre &quot;Ana Prueba&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar cada notificación con el modelo.</td></tr><tr><td>2</td><td>Guardar cada una directamente en la base, sin validarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada una da su error en el campo que corresponde. Paso 2: la base rechaza cada una y no queda ninguna notificación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Los destinatarios (D-1240, D-1241)

#### CP-2202 — Los destinatarios y su lectura

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2202)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los destinatarios y su lectura</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una notificación llegue a varios usuarios y al gerente por el canal &quot;Gestión&quot;, sin leer, y que cada uno la lea por su cuenta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1240, D-1241; CU-116, CU-118, RNF-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La notificación &quot;Alta de producto&quot; de CP-2200 guardada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y los empleados cajero1 y cajero2. Los destinatarios: cajero1, cajero2 y la gerente por el canal &quot;Personal&quot;, y la gerente por el canal &quot;Gestión&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar los cuatro destinatarios sin indicar si la leyeron.</td></tr><tr><td>2</td><td>Marcar como leída la de cajero1.</td></tr><tr><td>3</td><td>Marcar como leída la de la gerente por el canal &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los cuatro quedan guardados sin leer, y la gerente la tiene por los dos canales. Paso 2: solo la de cajero1 queda leída; las de cajero2 y la gerente, sin leer. Paso 3: la de la gerente por &quot;Gestión&quot; queda leída y la suya por &quot;Personal&quot;, sin leer.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2203 — Las reglas de los destinatarios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2203)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las reglas de los destinatarios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el modelo y la base rechacen que una notificación llegue dos veces al mismo usuario por el mismo canal, y un canal que no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencia)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1240</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La notificación &quot;Alta de producto&quot; de CP-2200 guardada, con cajero1 como destinatario por el canal &quot;Personal&quot;.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Por separado: otro destinatario cajero1 por el canal &quot;Personal&quot;; cajero2 por el canal &quot;Auditoría&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar cada destinatario con el modelo.</td></tr><tr><td>2</td><td>Guardar cada uno directamente en la base, sin validarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada uno da su error. Paso 2: la base rechaza cada uno y la notificación sigue con su único destinatario, cajero1.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. El borrado (D-1242)

#### CP-2204 — Borrar notificaciones y usuarios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2204)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Borrar notificaciones y usuarios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que borrar una notificación borre sus destinatarios, y que borrar un usuario borre los suyos sin cambiar las notificaciones que causó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1239, D-1242</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones &quot;Alta de producto&quot; y &quot;Modificación de producto&quot; de CP-2200 guardadas, cada una con los destinatarios cajero1 y cajero2 por el canal &quot;Personal&quot; y la gerente por el canal &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la precondición.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar la notificación &quot;Alta de producto&quot; (como lo hará el sistema al mes).</td></tr><tr><td>2</td><td>Borrar al empleado cajero1 (como lo haría un script de desarrollo) y leer de nuevo &quot;Modificación de producto&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la notificación y sus tres destinatarios desaparecen; &quot;Modificación de producto&quot; queda con los suyos. Paso 2: &quot;Modificación de producto&quot; queda con dos destinatarios, cajero2 y la gerente, y sigue con el mensaje, la referencia al número de cajero1 y el nombre &quot;Ana Prueba&quot;, sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
