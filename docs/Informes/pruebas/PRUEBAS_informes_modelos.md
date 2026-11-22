# Pruebas — Modelo del módulo de Informes

| | |
|---|---|
| **Módulo** | Informes estadísticos (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (respuesta 693): el modelo del informe, `InformeVenta`, con sus ventas (`InformeVenVenta`) y sus reservas (`InformeVenReserva`), y sus reglas (D-1047 a D-1049); quién accede (D-1050). Paso 9 (respuestas 858 a 863, 22/11/2026): el admin (D-1123, D-1124, D-1126) y la limpieza (D-1125). |
| **Código de pruebas** | `apps/informes/tests/test_models.py` y `apps/informes/tests/conftest.py` |
| **Documentos relacionados** | [PRUEBAS_ventas_modelos.md](../../Ventas/pruebas/PRUEBAS_ventas_modelos.md) (las ventas y las reservas) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1959 y D-1047 en adelante). "Estado" se completa después de implementar: los del paso 1, desde la fase verde 1 y la mutación 1 de informes.

---

## 1. Estrategia

- **Qué se prueba.** Los datos del informe y sus combinaciones válidas (D-1047, D-1048), sus ventas y sus reservas (D-1048) y que nada de lo que el informe usa se pueda borrar (D-1049).
- **Cómo.** Pruebas del modelo sobre la base de prueba (D-1051). Los informes se guardan directamente en la base: generarlos, con el cálculo y el PDF, es de los pasos 2 a 4. Cada valor que el modelo rechaza también lo rechaza la base; las combinaciones se verifican por el dato en que se informan, sin un texto para el usuario (como en pedidos, respuesta 540): los datos del informe los arma el sistema.
- **Archivos.** Los archivos de las pruebas se guardan en una carpeta temporal, no en la carpeta de archivos del sistema.
- **Datos.** Ventas y reservas de una ferretería, de octubre de 2026; la gerente Gabriela Gómez.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1047 | **El modelo del módulo** (paso 1; respuestas del autor 694 a 700 y 703, 20/11/2026). Una aplicación nueva, `informes`, con tres clases, con los nombres del modelo relacional salvo lo que se cambia. `InformeVenta`: `cod_informe` (`INF-` y ocho dígitos, único), `usuario` (quien lo generó; vacío solo en el automático), `es_automatico` (nuevo, como `Pedido.es_automatico`), `fecha_hora_creacion` (en el modelo relacional, `fecha_creacion` y `hora_creacion` por separado: se unen, como en pedidos; la lista las muestra por separado, como pide RF-17), `periodo_desde` y `periodo_hasta` (nuevos: el período que abarca, de uno o de varios meses completos; el automático, el mes anterior) y `archivo` (el PDF, en la carpeta `informes/` de los archivos del sistema, que no es pública; hasta 200 caracteres). `InformeVenVenta` (`InformeVen_Venta` en el modelo relacional): `informe` y `venta`, las ventas del período que entraron en el informe. `InformeVenReserva` (nueva, respuesta 699): `informe` y `reserva`, las reservas que entraron en el informe. Qué ventas y qué reservas entran lo define el cálculo (paso 2). Los id son la clave de Django. Los cambios al modelo relacional, en la sección 5. |
| D-1048 | **Las reglas del informe** (respuestas del autor 695 a 699, 20/11/2026). El código lo genera el sistema (paso 4): el formato lo controlan el modelo y la base solo como protección, como en pedidos, consultas, ventas y reservas. El usuario queda vacío si y solo si el informe es automático. El período empieza el primer día de un mes y termina el último día de un mes (de 28, 29, 30 o 31 días), y el comienzo no es posterior al fin. Que el período no sea futuro lo controla la generación a pedido (paso 6). La fecha y hora de creación, el período y el archivo son obligatorios. Una venta o una reserva figura una sola vez en cada informe, y puede figurar en varios: puede haber más de un informe del mismo período (respuesta 697; cada uno, una foto del momento en que se generó, con su código y su fecha). |
| D-1049 | **Un informe no se modifica ni se borra** (respuesta del autor 702, 20/11/2026). No hay ninguna operación para modificarlo o borrarlo; el admin solo lo muestra (paso 9). No se puede borrar el usuario que lo generó, ni una venta o una reserva que figura en un informe, ni un informe con ventas o reservas. |
| D-1050 | **Solo el gerente accede** (RF-16, RF-17; respuesta del autor 701 a, 20/11/2026). Generar, consultar, descargar, filtrar y buscar informes lo puede hacer solo el gerente, siempre, como el módulo de roles: no hay permisos del módulo, que podrían asignarse a otro rol. Un empleado no puede entrar &quot;bajo ninguna circunstancia&quot; (RF-17). Se prueba en las pantallas (pasos 6 a 8). |
| D-1051 | **Cómo se prueba el modelo.** Pruebas del modelo sobre la base de prueba, con los informes guardados directamente (como D-999 en pedidos). Las ventas y las reservas se guardan directamente en la base, con sus datos ya válidos. Los archivos se guardan en una carpeta temporal. |
| D-1123 | **El admin de los informes** (respuesta del autor 858, 22/11/2026; como el de pedidos, D-1044). Herramienta de respaldo durante el desarrollo: los informes solo se consultan; no se agregan, modifican ni borran (D-1049), y tampoco sus ventas y reservas. La lista muestra el código, si es automático, el comienzo y el fin del período, el usuario y la fecha y hora de creación, del más reciente al más viejo; se filtra por si es automático y se busca por el código. El detalle muestra todos los datos, de solo lectura, con las ventas y las reservas del informe. Nada de lo que se hace desde el admin se anuncia. |
| D-1124 | **El archivo en el admin** (respuesta del autor 859 a, 22/11/2026). Los PDF no son públicos (solo se entregan por las direcciones de la pantalla de informes, D-1108, D-1109): el detalle muestra el nombre del archivo (&quot;informes/INF-00000001.pdf&quot;) como texto, sin el enlace que arma Django, que no funcionaría. |
| D-1125 | **La limpieza** (respuesta del autor 860, 22/11/2026). No cambia: `poblar_ventas --limpiar` ya borra los informes, sus vínculos y sus archivos (D-1097); `poblar_inventario --limpiar` no los toca, porque no impiden borrar productos (con ventas o reservas falla igual sin borrar nada, D-1045). |
| D-1126 | **Cómo se prueba el admin** (respuesta del autor 863, 22/11/2026). Como el de pedidos (D-1046): con una sesión del admin de un gerente se piden las páginas del admin (la lista con su búsqueda y su filtro, el detalle) y se intenta agregar, modificar y borrar; se verifica lo que se muestra, que no cambie nada y que no se anuncie nada. En `apps/informes/tests/test_admin.py`. |

---

## 3. Casos de prueba

### 1. El informe (D-1047, D-1048)

#### CP-1959 — Guardar un informe automático y uno manual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1959)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guardar un informe automático y uno manual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se guarden los datos de un informe automático de un mes y los de uno manual de varios meses, con su archivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1047, D-1048; RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Las ventas de octubre de 2026 de cajero1: VTA-00000001, exitosa (26/10/2026 a las 10:30, total 900,00), y VTA-00000002 (27/10/2026 a las 11:00, ganancia 200,00), anulada por &quot;Mercadería defectuosa&quot; el 27/10/2026 a las 12:00 (pérdida por anulación 700,00). Las reservas de Juan Pérez: RVA-00000001 (26/10/2026 a las 09:00), confirmada el 26/10/2026 a las 10:00, y RVA-00000002 (27/10/2026 a las 09:00), anulada el 27/10/2026 a las 10:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar INF-00000001, automático, sin usuario, creado el 01/11/2026 a las 00:00, del período 01/10/2026 al 31/10/2026, con el archivo &quot;INF-00000001.pdf&quot;, y vincularle las dos ventas y las dos reservas.</td></tr><tr><td>2</td><td>Guardar INF-00000002, manual, de la gerente, creado el 20/11/2026 a las 22:05, del período 01/05/2026 al 31/10/2026, con el archivo &quot;INF-00000002.pdf&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se guarda con esos datos, sin usuario y como automático; el archivo queda en &quot;informes/INF-00000001.pdf&quot;, con su contenido; el informe tiene las dos ventas y las dos reservas. Paso 2: se guarda con la gerente, como manual, sin ventas ni reservas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1960 — El código del informe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1960)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El código del informe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el formato del código y que no se repita, en el modelo y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1047, D-1048; RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). El informe automático INF-00000001, sin usuario, creado el 01/11/2026 a las 00:00, del período 01/10/2026 al 31/10/2026, con el archivo &quot;INF-00000001.pdf&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar los códigos INF-00000002, INF-1, INF-000000001, inf-00000002, PED-00000002 e &quot;INF-0000000a&quot;, y guardar los inválidos directamente en la base.</td></tr><tr><td>2</td><td>Guardar otro informe con INF-00000001, validando y directamente en la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo INF-00000002 es válido; los demás se rechazan en el código, en el modelo y en la base. Paso 2: se rechaza en el modelo y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1961 — El usuario y el informe automático

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1961)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El usuario y el informe automático</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el modelo y la base rechacen un informe manual sin usuario y uno automático con usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1048</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Un informe del período 01/10/2026 al 31/10/2026, creado el 01/11/2026 a las 00:00, con el archivo &quot;INF-00000001.pdf&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar, validando y directamente en la base, un informe manual sin usuario.</td></tr><tr><td>2</td><td>Guardar, validando y directamente en la base, un informe automático con la gerente como usuario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechazan en el modelo, en el usuario, y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1962 — El período del informe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1962)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El período del informe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el período empiece el primer día de un mes, termine el último día de un mes y que el comienzo no sea posterior al fin, en el modelo y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1047, D-1048; CU-54, CU-55</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Un informe automático, sin usuario, creado el 01/11/2026 a las 00:00, con el archivo &quot;INF-00000001.pdf&quot;. Los períodos de cada paso.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar, validando y directamente en la base, cada período: del 02/10/2026 al 31/10/2026; del 01/10/2026 al 30/10/2026; del 01/10/2026 al 01/11/2026; del 01/02/2028 al 28/02/2028 (febrero de 2028 tiene 29 días).</td></tr><tr><td>2</td><td>Guardar, validando y directamente en la base, el período del 01/11/2026 al 31/10/2026 (el comienzo, posterior al fin).</td></tr><tr><td>3</td><td>Guardar los períodos del 01/10/2026 al 31/10/2026, del 01/05/2026 al 31/10/2026, del 01/02/2027 al 28/02/2027, del 01/02/2028 al 29/02/2028, del 01/04/2026 al 30/04/2026 y del 01/12/2025 al 31/01/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el primero se rechaza en el modelo en el comienzo del período, y los otros tres en el fin; todos, también en la base. Paso 2: se rechaza en el modelo en el fin del período, y en la base. Paso 3: se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1963 — Los datos obligatorios y el archivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1963)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos obligatorios y el archivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha y hora de creación, el período y el archivo sean obligatorios, y el largo del nombre del archivo, en el modelo y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1047, D-1048; CO-66</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Un informe automático INF-00000001, sin usuario, creado el 01/11/2026 a las 00:00, del período 01/10/2026 al 31/10/2026, con el archivo &quot;INF-00000001.pdf&quot;, al que se le quita o se le cambia un dato en cada paso.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar, validando y directamente en la base, el informe sin la fecha y hora de creación, sin el comienzo del período, sin el fin del período y sin el archivo.</td></tr><tr><td>2</td><td>Guardar, validando y directamente en la base, el informe con un archivo cuyo nombre, con la carpeta &quot;informes/&quot;, tiene 201 caracteres.</td></tr><tr><td>3</td><td>Guardar el informe con un archivo cuyo nombre, con la carpeta, tiene 200 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada uno se rechaza en el modelo, en su dato, y en la base. Paso 2: se rechaza en el modelo, en el archivo, y en la base. Paso 3: se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Las ventas y las reservas del informe (D-1048)

#### CP-1964 — Las ventas y las reservas del informe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1964)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las ventas y las reservas del informe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta o una reserva figure una sola vez en un informe y que pueda figurar en varios informes del mismo período.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1047, D-1048</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). La venta exitosa VTA-00000001 de cajero1 (26/10/2026 a las 10:30) y la reserva RVA-00000001 de Juan Pérez (26/10/2026 a las 09:00), confirmada el 26/10/2026 a las 10:00. El informe automático INF-00000001, sin usuario, creado el 01/11/2026 a las 00:00, del período 01/10/2026 al 31/10/2026, con el archivo &quot;INF-00000001.pdf&quot;, con VTA-00000001 y RVA-00000001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Vincular otra vez VTA-00000001 a INF-00000001, validando y directamente en la base.</td></tr><tr><td>2</td><td>Vincular otra vez RVA-00000001 a INF-00000001, validando y directamente en la base.</td></tr><tr><td>3</td><td>Guardar el informe manual INF-00000002, de la gerente, creado el 20/11/2026 a las 22:05, del mismo período, con el archivo &quot;INF-00000002.pdf&quot;, y vincularle VTA-00000001 y RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechazan en el modelo y en la base; INF-00000001 sigue con una venta y una reserva. Paso 3: se guarda; VTA-00000001 y RVA-00000001 figuran en los dos informes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Nada se borra (D-1049)

#### CP-1965 — Lo que usa un informe no se borra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1965)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que usa un informe no se borra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda borrar el usuario que generó un informe, una venta o una reserva que figura en un informe, ni un informe con ventas o reservas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1049</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). La venta exitosa VTA-00000001 de cajero1 (26/10/2026 a las 10:30) y la reserva RVA-00000001 de Juan Pérez (26/10/2026 a las 09:00), confirmada el 26/10/2026 a las 10:00. Del período 01/10/2026 al 31/10/2026: el informe automático INF-00000001, sin usuario, creado el 01/11/2026 a las 00:00, con el archivo &quot;INF-00000001.pdf&quot;, con VTA-00000001 y sin reservas; el automático INF-00000002, sin usuario, creado el 01/11/2026 a las 00:00, con el archivo &quot;INF-00000002.pdf&quot;, con RVA-00000001 y sin ventas; y el manual INF-00000003 de la gerente, creado el 20/11/2026 a las 22:05, con el archivo &quot;INF-00000003.pdf&quot;, sin ventas ni reservas (cada protección se prueba sola: mutación 1 de informes, respuesta 705).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar la gerente.</td></tr><tr><td>2</td><td>Borrar VTA-00000001 y, por separado, RVA-00000001.</td></tr><tr><td>3</td><td>Borrar INF-00000001.</td></tr><tr><td>4</td><td>Borrar INF-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4: se rechazan; la gerente, la venta, la reserva y los tres informes siguen, INF-00000001 con su venta, INF-00000002 con su reserva e INF-00000003 con la gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. El admin (D-1123 a D-1126)

#### CP-2035 — Lo que no se hace desde el admin de informes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2035)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se hace desde el admin de informes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que desde el admin no se agreguen, modifiquen ni borren informes ni sus ventas y reservas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1123, D-1126, D-1049</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin. Hay un oyente de prueba en el anuncio de operaciones. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com) y el empleado cajero1. Las ventas de octubre de 2026 de cajero1: VTA-00000001, exitosa, y VTA-00000002, anulada; las reservas de Juan Pérez: RVA-00000001, confirmada, y RVA-00000002, anulada. INF-00000001, automático, de octubre de 2026, creado el 01/11/2026 a las 00:00, con el archivo informes/INF-00000001.pdf, VTA-00000001, VTA-00000002, RVA-00000001 y RVA-00000002; INF-00000002, a pedido de la gerente, de mayo a octubre de 2026, creado el 20/11/2026 a las 22:05, con VTA-00000001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar agregar un informe.</td></tr><tr><td>2</td><td>Intentar guardar INF-00000001 con otro período, y borrarlo (también con la acción &quot;Eliminar&quot;).</td></tr><tr><td>3</td><td>Abrir INF-00000001 y buscar cómo agregar, modificar o borrar una de sus ventas o reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: el admin no lo permite (no hay botón para agregar ni para borrar, la acción de borrar no está y pedir las páginas responde que no tiene permiso); INF-00000001 sigue igual, con sus dos ventas y sus dos reservas. Paso 3: las ventas y las reservas se ven, sin campos para editar ni para borrar, y sin la fila para agregar. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2036 — La lista de los informes en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2036)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista de los informes en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las columnas, el orden, la búsqueda y el filtro de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1123, D-1126</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin. Hay un oyente de prueba en el anuncio de operaciones. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com) y el empleado cajero1. Las ventas de octubre de 2026 de cajero1: VTA-00000001, exitosa, y VTA-00000002, anulada; las reservas de Juan Pérez: RVA-00000001, confirmada, y RVA-00000002, anulada. INF-00000001, automático, de octubre de 2026, creado el 01/11/2026 a las 00:00, con el archivo informes/INF-00000001.pdf, VTA-00000001, VTA-00000002, RVA-00000001 y RVA-00000002; INF-00000002, a pedido de la gerente, de mayo a octubre de 2026, creado el 20/11/2026 a las 22:05, con VTA-00000001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista de los informes.</td></tr><tr><td>2</td><td>Buscar &quot;00000002&quot;.</td></tr><tr><td>3</td><td>Filtrar por los automáticos y, después, por los que no lo son.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las columnas código, automático, comienzo y fin del período, usuario y fecha y hora de creación; las filas INF-00000002 e INF-00000001, en ese orden. Paso 2: solo INF-00000002. Paso 3: el costado de la lista ofrece el filtro por automático, con sus opciones; los automáticos, solo INF-00000001; los que no, solo INF-00000002. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2037 — El detalle de un informe en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2037)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El detalle de un informe en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el detalle muestre todos los datos del informe, el nombre del archivo sin enlace y sus ventas y reservas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1123, D-1124, D-1126</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin. Hay un oyente de prueba en el anuncio de operaciones. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com) y el empleado cajero1. Las ventas de octubre de 2026 de cajero1: VTA-00000001, exitosa, y VTA-00000002, anulada; las reservas de Juan Pérez: RVA-00000001, confirmada, y RVA-00000002, anulada. INF-00000001, automático, de octubre de 2026, creado el 01/11/2026 a las 00:00, con el archivo informes/INF-00000001.pdf, VTA-00000001, VTA-00000002, RVA-00000001 y RVA-00000002; INF-00000002, a pedido de la gerente, de mayo a octubre de 2026, creado el 20/11/2026 a las 22:05, con VTA-00000001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir INF-00000001.</td></tr><tr><td>2</td><td>Abrir INF-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: INF-00000001, automático, sin usuario, el período del 01/10/2026 al 31/10/2026, el archivo &quot;informes/INF-00000001.pdf&quot; como texto (sin un enlace al archivo, respuesta 867), y sus ventas VTA-00000001 y VTA-00000002 y sus reservas RVA-00000001 y RVA-00000002. Paso 2: INF-00000002, a pedido, de la gerente, del 01/05/2026 al 31/10/2026, con VTA-00000001. Todos los datos, de solo lectura. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| Modelo relacional (`InformeVenta`, `InformeVen_Venta`), RF-16, CO-66 (D-1047, D-1048) | CP-1959 a CP-1963 |
| Las ventas y las reservas del informe (D-1047, D-1048) | CP-1964 |
| Un informe no se modifica ni se borra (D-1049) | CP-1965 |
| RF-16, RF-17: solo el gerente (D-1050) | En las pantallas (pasos 6 a 8) |
| El admin (D-1123, D-1124, D-1126) | CP-2035 a CP-2037 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (secciones 1.1 y 1.12).

| Dónde | Cambio | Decisión |
|---|---|---|
| Modelo relacional (`InformeVenta`) | `fecha_creacion` y `hora_creacion` pasan a `fecha_hora_creacion` (fecha y hora). Se agregan `id_usuario` (referencia a `Usuario`; vacía solo en el informe automático, CU-54), `es_automatico` (bool, not null), `periodo_desde` y `periodo_hasta` (date, not null: del primer día de un mes al último día de un mes). `cod_informe`: `INF-` y ocho dígitos. | D-1047, D-1048 |
| Modelo relacional (tabla nueva) | `InformeVen_Reserva` (`id_reserva`, `id_informe`; clave primaria por los dos), como `InformeVen_Venta`: las reservas que entraron en el informe. | D-1047 |
| CU-55 (pasos 2 a 4 y excepción 4), RF-16 | El período del informe a pedido puede abarcar varios meses: se elige de un MM/AAAA a otro MM/AAAA (el primero, no posterior al segundo). | D-1047 |
