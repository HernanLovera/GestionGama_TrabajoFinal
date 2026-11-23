# Pruebas — Fase roja 13 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 8, el admin de auditoría y la limpieza (D-1232 a D-1236) |
| **Pruebas** | CP-2196 y CP-2197 (`apps/auditoria/tests/test_admin.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_12.md](Pruebas_FVerde_Auditoria_12.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_admin.md](PRUEBAS_auditoria_admin.md)) y la resolución de D-1166 en [PRUEBAS_auditoria_usuarios_roles.md](PRUEBAS_auditoria_usuarios_roles.md), aprobados por el autor (respuestas 1067 a 1073). Las pruebas, aprobadas (respuesta 1074). Fuera del proyecto: el script `Extras/limpiar_base.py` (D-1235). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/auditoria/tests/test_admin.py`. El hook black pasa sin cambiar ningún archivo.

**2 fallan y ninguna pasa**, como se esperaba.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2196, CP-2197 | falla | Los logs y los reportes no están en el admin: `NoReverseMatch` (`auditoria_logauditoria_changelist`, `auditoria_reporteauditoria_changelist`). |
