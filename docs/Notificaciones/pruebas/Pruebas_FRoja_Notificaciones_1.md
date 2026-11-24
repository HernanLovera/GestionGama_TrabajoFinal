# Pruebas — Fase roja 1 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 1, el modelo (D-1238 a D-1243) |
| **Pruebas** | CP-2200 a CP-2204 (`apps/notificaciones/tests/test_models.py` y `apps/notificaciones/tests/conftest.py`) |
| **Ejecución anterior** | — (primera del módulo) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_notificaciones_modelos.md](PRUEBAS_notificaciones_modelos.md)) y las filas de la sección 1.14 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 1084 a 1091, 23/11/2026, con la aclaración sobre el borrado). Las pruebas, aprobadas con sus nombres (respuesta 1092). La aplicación `notificaciones` (`apps/notificaciones`, con `apps.py`, `migrations/` y `tests/`, sin modelos) y su lugar en `INSTALLED_APPS` de `config/settings/base.py`, agregados por Claude a pedido del autor (respuesta 1084). |

---

## 1. Ejecución

En el proyecto: `pytest apps/notificaciones`. `manage.py check` no encuentra problemas con la aplicación nueva; los hooks pasan.

## 2. Resumen

- **Las pruebas no cargan:** `ModuleNotFoundError: No module named 'apps.notificaciones.models'`. La aplicación existe, pero todavía no tiene los modelos.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2200 a CP-2204 | no carga | El `conftest.py` importa `Notificacion` y `UsuarioNotificacion` de `apps.notificaciones.models`, que no existe. |
