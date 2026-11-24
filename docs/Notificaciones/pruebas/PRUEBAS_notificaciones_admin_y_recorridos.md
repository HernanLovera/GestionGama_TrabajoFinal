# Pruebas — El admin de las notificaciones y el recorrido de CU-118

| | |
|---|---|
| **Módulo** | Notificaciones (el admin y el recorrido) |
| **Alcance de esta versión** | Pasos 7 y 8 del plan del módulo, hechos juntos a pedido del autor (respuestas 1162 a 1166): el admin de las notificaciones (D-1276), el recorrido de CU-118 (D-1277) y cómo se prueba (D-1278). CU-118. |
| **Código de pruebas** | `apps/notificaciones/tests/test_admin.py` y `apps/notificaciones/tests/test_recorridos.py` |
| **Documentos relacionados** | `docs/Auditoria/pruebas/PRUEBAS_auditoria_admin.md` (el admin de auditoría, D-1232), [PRUEBAS_notificaciones_panel.md](PRUEBAS_notificaciones_panel.md) (el panel, D-1244 a D-1254), `Extras/Casos_recorrido_por_CU.md` |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2244 y D-1276 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** El admin de las notificaciones: lo que muestra, sus filtros, su búsqueda y las copias de cada una, y que no se pueda agregar, modificar ni borrar nada (D-1276). El recorrido de CU-118 de principio a fin, por las pantallas reales (D-1277).
- **Cómo.** El admin, como el de auditoría: con una sesión del admin se piden sus páginas y se intenta agregar, modificar y borrar. El recorrido, con el cliente de pruebas de Django, como lo pide el navegador (D-1278). La hora del sistema se fija en el 23/11/2026 a las 12:00.
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - La gerente Gabriela Gómez (gerente@gama.com) y el empleado Martín Sosa (martin@gama.com).
  - Las notificaciones 1 a 3:

| N.º | Fecha y hora | Operación | Mensaje | Salió bien | Copias |
|---|---|---|---|---|---|
| 1 | 22/11/2026 10:00 | Alta de producto | Alta de producto: Caja de tornillos 6x40 (Martín Sosa). | Sí | Martín (Personal, leída); la gerente (Gestión, sin leer) |
| 2 | 23/11/2026 00:05 | Vencimiento de lotes | Vencimiento de lotes: &quot;Latex interior 4 L&quot;: 10 unidades vencidas. | Sí | Martín y la gerente (Personal, sin leer); la gerente (Gestión, sin leer) |
| 3 | 23/11/2026 09:00 | Llegada de pedido | No se pudo completar: Llegada de pedido: PED-00000044 de Bulonera Central: 120 unidades (Martín Sosa). | No | Martín (Personal, sin leer); la gerente (Gestión, sin leer) |

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1276 | **El admin de las notificaciones** (respuestas del autor 1162 a 1164, 23/11/2026). Herramienta de respaldo durante el desarrollo, solo para ver: no se agregan, modifican ni borran notificaciones ni sus copias (las crea el sistema, D-1262, y las borra solo la limpieza, D-1242, D-1273). La lista muestra el número, la fecha y hora, la operación, quién la causó y si salió bien, de la más reciente a la más antigua; se filtra por si salió bien y por la operación, y se busca por una parte del mensaje. Cada notificación muestra sus datos y, debajo, sus copias (el usuario, el canal y si la leyó), también de solo lectura; las copias no tienen una lista propia. Usa la misma regla de solo consulta que el admin de auditoría. |
| D-1277 | **El recorrido de CU-118** (respuesta del autor 1165, 23/11/2026). Un caso recorre CU-118 de principio a fin por las pantallas reales, como en los demás módulos; se suma a `Extras/Casos_recorrido_por_CU.md`. CU-116 y CU-117 no llevan recorrido. |
| D-1278 | **Cómo se prueba** (respuesta del autor 1166, 23/11/2026). El admin, en `apps/notificaciones/tests/test_admin.py`, como el de auditoría (D-1236); el recorrido, en `apps/notificaciones/tests/test_recorridos.py`. |

---

## 3. Casos de prueba

### 1. El admin (D-1276)

#### CP-2244 — Las notificaciones en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2244)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las notificaciones en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la lista de las notificaciones en el admin, sus filtros y su búsqueda, cada notificación con sus copias de solo lectura, y que no se pueda agregar, modificar ni borrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django con los modelos de notificaciones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1276, D-1278</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión del admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las notificaciones 1, 2 y 3.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la lista de las notificaciones.</td></tr><tr><td>2</td><td>Filtrar por las que no salieron bien; después, por la operación &quot;Vencimiento de lotes&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;tornillos&quot;.</td></tr><tr><td>4</td><td>Abrir la notificación 2.</td></tr><tr><td>5</td><td>Intentar agregar una notificación, modificar la 2 y borrarla.</td></tr><tr><td>6</td><td>Buscar la lista de las copias en el admin.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la 3, la 2 y la 1, en ese orden, con su número, fecha y hora, operación, quién la causó (la 2, &quot;Sistema&quot;) y si salió bien. Paso 2: la 3; la 2. Paso 3: la 1. Paso 4: sus datos y sus tres copias (Martín por &quot;Personal&quot;, la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;, sin leer), sin campos para editar, sin botón para guardar ni para borrar copias o agregar otras. Paso 5: no hay botón para agregar; agregar, guardar y borrar se rechazan; la 2 queda igual, con sus copias. Paso 6: no existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. El recorrido (D-1277)

#### CP-2245 — Recorrido de CU-118: consultar notificaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2245)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido de CU-118: consultar notificaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-118 de principio a fin: el punto, la lista con sus filtros, abrir una notificación que pasa a leída, y la pestaña &quot;Gestión&quot; del gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas), caja negra (recorrido del caso de uso)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1277; D-1244 a D-1253; CU-118</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las notificaciones 1, 2 y 3; Martín y la gerente, con sesión.</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Martín carga una pantalla del sistema (el inventario) y se consulta su punto.</td></tr><tr><td>2</td><td>Abre el panel (&quot;Todas&quot;).</td></tr><tr><td>3</td><td>Elige &quot;Leídas&quot; y después &quot;No leídas&quot;.</td></tr><tr><td>4</td><td>Abre la notificación 3.</td></tr><tr><td>5</td><td>Elige &quot;No leídas&quot; otra vez.</td></tr><tr><td>6</td><td>La gerente carga el inventario, se consulta su punto y elige la pestaña &quot;Gestión&quot;.</td></tr><tr><td>7</td><td>La gerente abre la notificación 1 desde &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la pantalla tiene el panel; el punto, con 2 sin leer. Paso 2: la 3, la 2 y la 1, de la más reciente a la más antigua, con su fecha y hora, la 1 leída y las otras sin leer. Paso 3: la 1; la 3 y la 2. Paso 4: la ventana con su mensaje completo; la 3 queda leída y el punto baja a 1. Paso 5: solo la 2. Paso 6: el punto, con 1, y &quot;Gestión (3)&quot;; la pestaña trae la 3, la 2 y la 1. Paso 7: la copia de &quot;Gestión&quot; de la 1 queda leída y el rótulo pasa a &quot;Gestión (2)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
