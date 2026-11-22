# Pruebas — Fase roja 5 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 5, el informe mensual automático (D-1100 a D-1105) |
| **Pruebas** | CP-2011 a CP-2017 (`apps/informes/tests/test_automatico.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_4.md](Pruebas_FRoja_Informes_4.md) |
| **Cambios en el proyecto** | Las pruebas y el documento de pruebas ([PRUEBAS_informes_automatico.md](PRUEBAS_informes_automatico.md)), aprobados por el autor (respuestas 798 a 807, 21/11/2026), con la corrección del único gerente (D-1101, D-1102, CP-2011 y CP-2015; respuesta 807); las filas del CU-54 en la sección 1.12 de `Extras/Cambios_pendientes_documentacion3.md`. |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes`. El hook black pasa con las pruebas.

Antes, en la copia del proyecto, con una tarea `generar_informe_mensual` provisoria que solo lanzaba un error (borrada después): 6 pruebas fallan recién al llamar a la tarea, y CP-2017, porque la tarea no está programada.

## 2. Resumen

- **`test_automatico.py` no carga:** no puede importar `generar_informe_mensual`, porque `apps/informes/tasks.py` todavía no existe. Las 7 pruebas de CP-2011 a CP-2017 no llegan a correr.
- Las 52 pruebas del modelo, el cálculo, los gráficos y el PDF siguen pasando.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `apps/informes/tests/test_automatico.py` (CP-2011 a CP-2017, 7 pruebas) | error al cargar | `ModuleNotFoundError: No module named 'apps.informes.tasks'`: no existe la tarea; tampoco su entrada en `CELERY_BEAT_SCHEDULE`. |
