# Pruebas — Fase roja 8 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 3, los logs de los inicios y cierres de sesión (D-1182 a D-1187) |
| **Pruebas** | CP-2139 a CP-2145 (`apps/usuarios/tests/test_auditoria_sesiones.py`) y CP-2138, con las cuatro operaciones de sesión en su tabla (`apps/auditoria/tests/test_cobertura.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_7.md](Pruebas_FVerde_Auditoria_7.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_sesiones.md](PRUEBAS_auditoria_sesiones.md)) y la fila de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 991 a 997). Las pruebas y sus nombres, aprobados (respuesta 998). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/usuarios/tests/test_auditoria_sesiones.py apps/auditoria/tests/test_cobertura.py`. El hook black pasa sin cambiar ningún archivo.

**8 fallan y ninguna pasa**, como se esperaba.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2139, CP-2141, CP-2144 | falla | Las sesiones no dejan log. |
| CP-2140 | falla | Sin log, la sesión se inicia igual. |
| CP-2142, CP-2143, CP-2145 | falla | No hay log que pueda fallar: no se anuncia ninguna falla; la sesión vencida se borra. |
| CP-2138 | falla | Esperada (D-1180): ahora solo por &quot;Reporte de auditoría generado&quot;, del paso 6; las cuatro de sesión ya tienen su caso en la tabla. |
