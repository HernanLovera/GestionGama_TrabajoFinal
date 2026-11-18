# Pruebas — Fase verde 13 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: registrar una venta en efectivo (paso 7) |
| **Pruebas** | Todas las del proyecto; detalle de CP-699 y CP-709 a CP-712 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_16.md](Pruebas_FRoja_Ventas_16.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código: se ajustó la prueba de CP-699 y se agregaron CP-709 a CP-712. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1775** |
| Pasaron (`.`) | **1769** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Cobertura de `apps/ventas/views/registro.py`: **100 %** (era 93 % en la fase verde 12).

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-699 (prueba ajustada) | 1 | PASÓ |
| CP-709 | 1 | PASÓ |
| CP-710 | 7 | PASARON |
| CP-711 | 1 | PASÓ |
| CP-712 | 1 | PASÓ |

**Interpretación.** Los casos nuevos y el ajustado pasan, y el resto del proyecto sigue pasando. Las 6 omitidas son las mismas de las ejecuciones anteriores.
