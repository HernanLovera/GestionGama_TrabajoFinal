# Pruebas — Fase roja 4 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 4, el PDF del informe y su registro (D-1081 a D-1089) |
| **Pruebas** | CP-1994 a CP-2002 (`apps/informes/tests/test_pdf.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_3.md](Pruebas_FRoja_Informes_3.md) |
| **Cambios en el proyecto** | Las pruebas y el documento de pruebas ([PRUEBAS_informes_pdf.md](PRUEBAS_informes_pdf.md)), aprobados por el autor (respuestas 767 a 777, 21/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes`. El hook black pasa con las pruebas.

Antes, en la copia del proyecto, con una función `html_del_informe` provisoria que solo lanzaba un error (borrada después): las 9 pruebas arman sus datos sin error y fallan recién al llamar a `html_del_informe` o a `InformeVenta.generar` (que todavía no existe).

## 2. Resumen

- **`test_pdf.py` no carga:** no puede importar `html_del_informe`, porque `apps/informes/pdf.py` todavía no existe. Las 9 pruebas de CP-1994 a CP-2002 no llegan a correr.
- Las 43 pruebas del modelo, del cálculo y de los gráficos siguen pasando.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `apps/informes/tests/test_pdf.py` (CP-1994 a CP-2002, 9 pruebas) | error al cargar | `ModuleNotFoundError: No module named 'apps.informes.pdf'`: no existe `html_del_informe`; tampoco `InformeVenta.generar`. |
