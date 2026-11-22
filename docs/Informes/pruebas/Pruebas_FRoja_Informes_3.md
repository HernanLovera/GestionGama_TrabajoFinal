# Pruebas — Fase roja 3 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 3, los gráficos del informe (D-1070 a D-1080) |
| **Pruebas** | CP-1984 a CP-1993 (`apps/informes/tests/test_graficos.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_2.md](Pruebas_FRoja_Informes_2.md) |
| **Cambios en el proyecto** | Las pruebas y el documento de pruebas ([PRUEBAS_informes_graficos.md](PRUEBAS_informes_graficos.md)), aprobados por el autor (respuestas 750 a 758, 760 y 761, 21/11/2026); la fila del CU-55 (de dos a doce meses) en la sección 1.12 de `Extras/Cambios_pendientes_documentacion3.md`. |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes`. El hook black pasa con las pruebas.

Antes, en la copia del proyecto, con una función `graficos_del_informe` provisoria que solo lanzaba un error (borrada después): las 10 pruebas arman sus datos sin error y fallan recién al llamar a la función.

## 2. Resumen

- **`test_graficos.py` no carga:** no puede importar `graficos_del_informe`, porque `apps/informes/graficos.py` todavía no existe. Las 10 pruebas de CP-1984 a CP-1993 no llegan a correr.
- Las 33 pruebas del modelo y del cálculo (`test_models.py` y `test_calculo.py`) siguen pasando.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `apps/informes/tests/test_graficos.py` (CP-1984 a CP-1993, 10 pruebas) | error al cargar | `ModuleNotFoundError: No module named 'apps.informes.graficos'`: no existe `graficos_del_informe`. |
