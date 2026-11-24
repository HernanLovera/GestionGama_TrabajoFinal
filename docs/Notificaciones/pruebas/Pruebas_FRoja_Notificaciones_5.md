# Pruebas — Fase roja 5 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: pasos 5 y 6, los avisos de los casos de uso y la limpieza de las notificaciones (D-1270 a D-1275) |
| **Pruebas** | CP-2239 a CP-2243 (`apps/notificaciones/tests/test_limpieza.py`, `apps/notificaciones/tests/test_destinatarios.py` y `apps/proveedores/tests/test_vistas_consulta_manual.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Notificaciones_4.md](Pruebas_FVerde_Notificaciones_4.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_notificaciones_avisos_y_limpieza.md](PRUEBAS_notificaciones_avisos_y_limpieza.md)), la nota de D-1273 en D-1242 y las filas de la sección 1.14 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 1149 a 1158, 23/11/2026). Las pruebas, aprobadas con sus nombres (respuesta 1159): la nueva de la limpieza, la tabla de las pruebas de los destinatarios con sus dos cambios y dos pruebas más, y CP-1616 de la consulta manual (el aviso lleva a quien hizo la consulta). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/notificaciones apps/proveedores/tests/test_vistas_consulta_manual.py`; y lo mismo sin `test_limpieza.py`, para ver el resto. Los hooks pasan.

## 2. Resumen

- **La prueba de la limpieza no carga:** `ModuleNotFoundError: No module named 'apps.notificaciones.tasks'`. Todavía no existe la tarea.
- **Sin ella, 4 fallan y 137 pasan.**

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-2241 a CP-2243 | no carga | No existe `apps.notificaciones.tasks`. |
| CP-2239, pasos 2 y 3 | falla | &quot;Correos de consulta no enviados&quot; todavía es solo del gerente. |
| CP-2240 | falla | &quot;Correo no enviado&quot; todavía es solo del gerente. |
| CP-2227 (la cobertura) | falla | La tabla del código no tiene todavía los dos cambios. |
| CP-1616 / CP-2239 paso 1 | falla | El aviso de los correos de la consulta todavía va sin usuario. |
| Las demás del módulo y de la consulta manual | pasan | |
