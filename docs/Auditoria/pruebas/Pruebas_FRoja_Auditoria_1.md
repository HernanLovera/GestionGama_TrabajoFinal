# Pruebas — Fase roja 1 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 1, el modelo (D-1128 a D-1135) |
| **Pruebas** | CP-2042 a CP-2048 (`apps/auditoria/tests/test_models.py` y `apps/auditoria/tests/conftest.py`) |
| **Ejecución anterior** | — (primera del módulo) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md)) y las filas de las secciones 1.1 y 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 878 a 890, 22/11/2026). Las pruebas, aprobadas con los nombres de los modelos, sus campos y sus relaciones (respuesta 891). La aplicación `auditoria` (`apps/auditoria`, con `apps.py`, `migrations/` y `tests/`, sin modelos) y su lugar en `INSTALLED_APPS` de `config/settings/base.py`, agregados por Claude a pedido del autor (respuestas 880 y 891). |

---

## 1. Ejecución

En el proyecto: `pytest apps/auditoria`. `manage.py check` no encuentra problemas con la aplicación nueva; los hooks pasan.

## 2. Resumen

- **Las pruebas no cargan:** `ModuleNotFoundError: No module named 'apps.auditoria.models'`. La aplicación existe, pero todavía no tiene los modelos.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2042 a CP-2048 | no carga | El `conftest.py` importa `LogAuditoria`, `LogReporte` y `ReporteAuditoria` de `apps.auditoria.models`, que no existe. |
