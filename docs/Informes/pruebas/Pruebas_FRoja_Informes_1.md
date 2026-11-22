# Pruebas — Fase roja 1 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Informes estadísticos: paso 1, el modelo (D-1047 a D-1049, D-1051) |
| **Pruebas** | CP-1959 a CP-1965 (`apps/informes/tests/test_models.py`) |
| **Ejecución anterior** | — (es la primera del módulo) |
| **Cambios en el proyecto** | Las pruebas y el documento de pruebas, aprobados por el autor (respuestas 693 a 703, 20/11/2026). A pedido del autor, la aplicación `informes` creada sin modelos (`__init__.py`, `apps.py` y `migrations/__init__.py`) y agregada a `INSTALLED_APPS` en `config/settings/base.py`; el autor ya había agregado `weasyprint==70.0` a `requirements.txt`. |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes`. Los hooks de pre-commit pasan con los archivos nuevos y `config/settings/base.py`; `manage.py check` no encuentra problemas.

## 2. Resumen

- **`apps/informes/tests` no carga:** el `conftest.py` no puede importar `InformeVenta`, `InformeVenVenta` ni `InformeVenReserva`, porque `apps/informes/models.py` todavía no existe. Las 21 pruebas de CP-1959 a CP-1965 no llegan a correr.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `apps/informes/tests` (CP-1959 a CP-1965, 21 pruebas) | error al cargar | `ModuleNotFoundError: No module named 'apps.informes.models'`: no existen `InformeVenta`, `InformeVenVenta` ni `InformeVenReserva`. |
