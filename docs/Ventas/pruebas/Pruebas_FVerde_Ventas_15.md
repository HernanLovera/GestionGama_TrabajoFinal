# Pruebas — Fase verde 15 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 29/10/2026 |
| **Módulo** | Gestión de ventas: el cobro con Mercado Pago con la pasarela simulada (paso 8) |
| **Pruebas** | Todas las del proyecto; detalle de CP-742 (ajustado), CP-759 y CP-760 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_18.md](Pruebas_FRoja_Ventas_18.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código: se ajustó la prueba de CP-742 y se agregaron CP-759 y CP-760. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1870** |
| Pasaron (`.`) | **1864** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Cobertura de `apps/ventas/views/cobro.py` y `apps/ventas/views/registro.py`: **100 %**.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-742 (prueba ajustada) | 1 | PASÓ |
| CP-759 | 1 | PASÓ |
| CP-760 | 1 | PASÓ |

**Interpretación.** El caso ajustado y los dos nuevos pasan, y el resto del proyecto sigue pasando (antes eran 1862). Las 6 omitidas son las mismas de las ejecuciones anteriores.
