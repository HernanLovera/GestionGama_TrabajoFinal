# Pruebas — Fase roja 3 (TDD) — General

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Alcance** | Hojas de estilo de las pantallas |
| **Pruebas** | `apps/comun/tests/test_estilos.py`, clase `TestHojasDeEstilo` (CP-682, CP-683) |
| **Documento de pruebas** | [PRUEBAS_general.md](PRUEBAS_general.md) (D-358, sección 3) |
| **Ejecución anterior** | [Pruebas_FVerde_General_2.md](Pruebas_FVerde_General_2.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

La pantalla de descuentos carga `inventario.css`, heredado del prototipo visual, y las reglas que comparten las pantallas están repartidas en las hojas de inventario y descuentos. El autor decidió reunir lo compartido en `pantallas.css` y que cada pantalla cargue solo su propia hoja (D-358), antes de seguir con el paso 6 de ventas.

## 2. Ejecución

`pytest apps/comun/tests/test_estilos.py`, con el código actual.

| CP | Resultado | Por qué falla |
|---|---|---|
| CP-682 | Falla | La pantalla de inventario no carga `pantallas.css` (no existe). |
| CP-683 | Falla | La pantalla de descuentos no carga `pantallas.css`; además carga `inventario.css`. |

Las dos fallan por lo que corrige D-358. Ninguna falla por un error de las pruebas.
