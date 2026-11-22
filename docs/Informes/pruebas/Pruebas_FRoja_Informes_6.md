# Pruebas — Fase roja 6 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: pasos 7 y 8, la pantalla de informes (D-1106 a D-1114) |
| **Pruebas** | CP-2018 a CP-2025 (`apps/informes/tests/test_vistas_informes.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_5.md](Pruebas_FRoja_Informes_5.md) |
| **Cambios en el proyecto** | Las pruebas y el documento de pruebas ([PRUEBAS_informes_pantalla.md](PRUEBAS_informes_pantalla.md)), aprobados por el autor (respuestas 810 a 823, 21/11/2026), con los nombres de las direcciones y la dirección con el número interno del informe (respuesta 823 a); las filas del CU-56 y el CU-57 en la sección 1.12 de `Extras/Cambios_pendientes_documentacion3.md`. |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes/tests/test_vistas_informes.py`. El hook black pasa con las pruebas.

Antes, en la copia del proyecto, con direcciones provisorias que solo lanzaban un error (borradas después): 7 pruebas fallan recién al pedir la pantalla, y CP-2018, porque la entrada &quot;Informes&quot; del menú no lleva a la pantalla.

## 2. Resumen

- **Las 8 fallan:** no existen las direcciones del módulo (`NoReverseMatch: 'informes' is not a registered namespace`).
- Las 59 pruebas anteriores de informes siguen pasando.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2018 a CP-2025 (8 pruebas) | falla | `NoReverseMatch: 'informes' is not a registered namespace`: no existen la pantalla, la ventana del informe, el PDF ni la descarga. |
