# Pruebas — El admin de auditoría y la limpieza

| | |
|---|---|
| **Módulo** | Auditoría (el admin y la limpieza) |
| **Alcance de esta versión** | Paso 8 del plan del módulo (respuestas 1067 a 1072): el admin de los logs y de los reportes (D-1232), el archivo del reporte en el admin (D-1233), lo que se hace desde el admin de los otros módulos (D-1234, resuelve D-1166), la limpieza y los datos de ejemplo (D-1235, con D-1132) y cómo se prueba (D-1236). RNF-01 a RNF-03. |
| **Código de pruebas** | `apps/auditoria/tests/test_admin.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (los modelos, D-1128 a D-1135), [PRUEBAS_auditoria_usuarios_roles.md](PRUEBAS_auditoria_usuarios_roles.md) (D-1166), `docs/Informes/pruebas/PRUEBAS_informes_modelos.md` (el admin de informes, D-1123 a D-1126) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2196 y D-1232 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** El admin de los logs y de los reportes: lo que muestra, su búsqueda y sus filtros, y que no se pueda agregar, modificar ni borrar nada (D-1232, D-1233). Lo que no cambia (D-1234, D-1235) no lleva casos nuevos.
- **Cómo.** Como el admin de informes (D-1236): con una sesión del admin se piden las páginas del admin, como lo haría el navegador, y se intenta agregar, modificar y borrar.
- **Datos.** Una sesión del admin (un superusuario, sin el rol de gerente). La gerente Gabriela Gómez y el empleado Martín Sosa. Los logs: 121, un inicio de sesión de Martín (Inicio de sesión, Usuarios) del 16/11/2026 a las 08:00:00; 122, una modificación de producto de la gerente (Modificación, Inventario) del 18/11/2026 a las 10:00:00; 123, un vencimiento de lotes del sistema (Baja, Inventario) del 19/11/2026 a las 00:05:00. El reporte RPA-00000001 de la gerente, del 16/11/2026 al 18/11/2026, creado el 23/11/2026 a las 09:10, con los logs 121 y 122.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1232 | **El admin de los logs y de los reportes** (respuesta del autor 1067 a, 23/11/2026; como el de informes, D-1123). Herramienta de respaldo durante el desarrollo: los logs y los reportes solo se consultan; no se agregan, modifican ni borran (D-1131), y tampoco los vínculos de un reporte con sus logs. Logs: la lista muestra el ID, la fecha y hora, el tipo de operación, la operación, el módulo y el usuario (el nombre guardado, o &quot;Sistema&quot;), del más reciente al más viejo; se filtra por el tipo de operación, el módulo y el usuario, y se busca por el ID o la operación; el detalle muestra todos los datos, de solo lectura, con la instancia anterior y la posterior. Reportes: la lista muestra el código, el comienzo y el fin del período, el usuario y la fecha y hora de creación, del más reciente al más viejo; se busca por el código; el detalle muestra todos los datos, de solo lectura, con los logs del reporte. Nada de lo que se hace desde el admin se anuncia. |
| D-1233 | **El archivo del reporte en el admin** (como el informe, D-1124). Los PDF no son públicos (solo se entregan por las direcciones de la pestaña de reportes, D-1216, D-1217): el detalle muestra el nombre del archivo (&quot;reportes/RPA-00000001.pdf&quot;) como texto, sin el enlace que arma Django, que no funcionaría. |
| D-1234 | **Lo que se hace desde el admin de los otros módulos** (respuestas del autor 1068, 1071 y 1072 a, 23/11/2026; resuelve D-1166). El admin de los otros módulos queda como está: sus altas, ediciones y acciones (las altas y ediciones de inventario, las ediciones de descuentos, clientes, proveedores y roles, y las bajas y reactivaciones) no dejan log. Es una limitación conocida: el admin es una herramienta de desarrollo, que el negocio no usa; todo lo que se hace por las pantallas deja su log. |
| D-1235 | **La limpieza y los datos de ejemplo** (respuestas del autor 1069 y 1070, 23/11/2026; con D-1132). No cambian: los `--limpiar` de los comandos `poblar_*` no borran logs ni reportes, y los datos de ejemplo que cargan esos comandos no dejan logs (los crean métodos de los modelos que no registran logs). No llevan pruebas. El script de la limpieza de la base, que no borra logs ni reportes, se guarda fuera del proyecto, en `Extras/limpiar_base.py`. |
| D-1236 | **Cómo se prueba el admin** (respuesta del autor 1067 a, 23/11/2026; como el de informes, D-1126). Con una sesión del admin se piden las páginas del admin (las listas con su búsqueda y sus filtros, los detalles) y se intenta agregar, modificar y borrar; se verifica lo que se muestra, que no cambie nada y que no se anuncie nada. En `apps/auditoria/tests/test_admin.py`. |

---

## 3. Casos de prueba

#### CP-2196 — Los logs en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2196)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los logs en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la lista de los logs en el admin, sus filtros y su búsqueda, el detalle de solo lectura, y que no se pueda agregar, modificar ni borrar un log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django con los modelos de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1232, D-1236</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión del admin y un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121, 122 y 123.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la lista de los logs.</td></tr><tr><td>2</td><td>Filtrar por el módulo &quot;Inventario&quot;; después, por el tipo &quot;Inicio de sesión&quot;; después, por el usuario &quot;Sistema&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;122&quot;.</td></tr><tr><td>4</td><td>Abrir el detalle del log 122.</td></tr><tr><td>5</td><td>Intentar agregar un log, modificar el 122 y borrarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los logs 123, 122 y 121, en ese orden, con su ID, fecha y hora, tipo, operación, módulo y usuario (el 123, &quot;Sistema&quot;). Paso 2: el 123 y el 122; el 121; el 123. Paso 3: el 122. Paso 4: sus datos y sus instancias, sin campos para editar ni botón para guardar o borrar. Paso 5: no hay botón para agregar; agregar, guardar y borrar se rechazan; el log 122 queda igual; no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2197 — Los reportes en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2197)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los reportes en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la lista de los reportes en el admin y su búsqueda, el detalle de solo lectura con sus logs y el nombre del archivo, y que no se pueda agregar, modificar ni borrar un reporte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django con los modelos de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1232, D-1233, D-1236</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión del admin y un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">RPA-00000001, con los logs 121 y 122.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la lista de los reportes.</td></tr><tr><td>2</td><td>Buscar &quot;0001&quot;; después, &quot;RPA-9&quot;.</td></tr><tr><td>3</td><td>Abrir el detalle de RPA-00000001.</td></tr><tr><td>4</td><td>Intentar agregar un reporte, modificar RPA-00000001 y borrarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RPA-00000001, con el comienzo y el fin del período, la gerente y la fecha y hora de creación. Paso 2: RPA-00000001; ningún reporte. Paso 3: sus datos, el archivo &quot;reportes/RPA-00000001.pdf&quot; como texto (sin enlace) y los logs 121 y 122, sin campos para editar ni botón para guardar o borrar. Paso 4: no hay botón para agregar; agregar, guardar y borrar se rechazan; el reporte y sus vínculos quedan iguales; no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Elemento → casos

| Elemento | Casos |
|---|---|
| D-1232 | CP-2196, CP-2197 |
| D-1233 | CP-2197 |
| D-1234 | Sin casos: no cambia nada |
| D-1235 | Sin casos (respuesta 1069) |
| D-1236 | CP-2196, CP-2197 |
