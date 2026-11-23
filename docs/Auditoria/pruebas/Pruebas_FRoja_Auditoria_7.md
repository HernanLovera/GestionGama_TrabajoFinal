# Pruebas — Fase roja 7 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 2f, los logs de informes y el cierre del paso 2 (D-1177 a D-1181) |
| **Pruebas** | CP-2135 a CP-2137 (`apps/informes/tests/test_auditoria.py`) y CP-2138 (`apps/auditoria/tests/test_cobertura.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_6.md](Pruebas_FVerde_Auditoria_6.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_informes.md](PRUEBAS_auditoria_informes.md)) y la fila de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 982 a 987). Las pruebas y sus nombres, aprobados (respuesta 988). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/informes/tests/test_auditoria.py apps/auditoria/tests/test_cobertura.py`. El hook black pasa sin cambiar ningún archivo.

**4 fallan y ninguna pasa**, como se esperaba.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2135, CP-2136 | falla | Los informes no dejan log. |
| CP-2137 | falla | Sin log, el informe se guarda igual: no hay log que pueda fallar. |
| CP-2138 | falla | Las cinco operaciones que todavía no tienen caso: las cuatro de sesión (paso 3) y el reporte de auditoría (paso 6). Los otros dos controles ya se cumplen: la tabla no nombra operaciones fuera de la lista y cada uno de sus casos existe. Esta falla sigue después de implementar el paso 2f, hasta los pasos 3 y 6 (D-1180). |
