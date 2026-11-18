# Pruebas — Fase verde 25 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: corrección de las pautas, después de la mutación 24 |
| **Pruebas** | Todas las de ventas (`apps/ventas/tests`); detalle de CP-705, paso 3 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_34.md](Pruebas_FRoja_Ventas_34.md) |
| **Cambio previo a esta ejecución** | Aprobado por el autor (08/11/2026), verificado en una copia (las pruebas de las pantallas de ventas y los hooks) y aplicado con respaldo: se sacó del formulario de los filtros el control de la pestaña, que repetía lo que hace la vista (P01, equivalente), y del comprobante vencido la línea del método, que siempre es efectivo (P18, equivalente). |
| **Comando** | `pytest apps/ventas` |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **662** |
| Pasaron | **662** |
| Fallaron | **0** |

CP-705, paso 3: PASÓ. Los formularios y las vistas de ventas siguen cubiertos al 100 %. El cambio toca solo ventas: la suite completa pasó en la fase verde 24 (2249).
