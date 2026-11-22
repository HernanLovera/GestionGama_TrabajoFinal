# Pruebas — Fase roja 2 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 2, el cálculo de los datos del informe (D-1059 a D-1068) |
| **Pruebas** | CP-1972 a CP-1983 (`apps/informes/tests/test_calculo.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_1.md](Pruebas_FRoja_Informes_1.md) |
| **Cambios en el proyecto** | Las pruebas y el documento de pruebas ([PRUEBAS_informes_calculo.md](PRUEBAS_informes_calculo.md)), aprobados por el autor (respuestas 706 a 721 y 734 a 746, 20/11 y 21/11/2026), con la corrección de los códigos de producto (sin guiones: el sistema solo admite letras mayúsculas y números); las filas de la sección 1.12 de `Extras/Cambios_pendientes_documentacion3.md`. |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes`. El hook black pasa con las pruebas.

Antes, en la copia del proyecto, con una función `datos_del_informe` provisoria que solo lanzaba un error (borrada después): las 12 pruebas arman sus datos sin error y fallan recién al llamar al cálculo.

## 2. Resumen

- **`test_calculo.py` no carga:** no puede importar `datos_del_informe`, porque `apps/informes/servicios.py` todavía no existe. Las 12 pruebas de CP-1972 a CP-1983 no llegan a correr.
- Las 21 pruebas del modelo (`test_models.py`, CP-1959 a CP-1965) siguen pasando.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `apps/informes/tests/test_calculo.py` (CP-1972 a CP-1983, 12 pruebas) | error al cargar | `ModuleNotFoundError: No module named 'apps.informes.servicios'`: no existe `datos_del_informe`. |
