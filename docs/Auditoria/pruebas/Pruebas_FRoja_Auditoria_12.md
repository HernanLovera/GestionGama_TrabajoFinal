# Pruebas — Fase roja 12 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 6, generar el reporte (D-1223 a D-1231), hecho después del 7 |
| **Pruebas** | CP-2184 a CP-2195 (`apps/auditoria/tests/test_generar_reporte.py`); CP-2138, con &quot;Reporte de auditoría generado&quot; en su tabla (`apps/auditoria/tests/test_cobertura.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_11.md](Pruebas_FVerde_Auditoria_11.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_generar_reporte.md](PRUEBAS_auditoria_generar_reporte.md)), aprobado por el autor (respuestas 1041 a 1048 y 1063). Las pruebas y sus nombres, aprobados (respuesta 1064). |

---

## 1. Ejecución

En el proyecto: `pytest apps/auditoria/tests/test_generar_reporte.py` y `pytest apps/auditoria/tests/test_cobertura.py`. El hook black pasa sin cambiar ningún archivo.

**Las pruebas de CP-2184 a CP-2195 no cargan**, como se esperaba. **CP-2138 ya pasa**: su tabla tiene el caso del log del reporte (CP-2190), que existe en las pruebas; deja de ser una falla esperada (D-1180).

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2184 a CP-2195 | no cargan | No existe la tarea del reporte: `cannot import name 'tasks' from 'apps.auditoria'`. |
| CP-2138 | pasa | La tabla tiene las 72 operaciones con su caso. |
