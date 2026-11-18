# Pruebas — Fase verde 23 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de ventas: cancelar una reserva (paso 10a), los huecos de la mutación 22 |
| **Pruebas** | Todas las del proyecto; detalle de CP-787 y CP-798 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_32.md](Pruebas_FRoja_Ventas_32.md) |
| **Cambio previo a esta ejecución** | CP-787 y CP-798 ajustados, con la aprobación del autor (06/11/2026): el orden de los productos y, en CP-787, la cruz de la ventana. El código del sistema no cambió. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1978** |
| Pasaron (`.`) | **1972** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-787 (ajustado) | 1 | PASÓ |
| CP-798 (ajustado) | 1 | PASÓ |

**Interpretación.** Las dos pruebas ajustadas pasan con el sistema tal como está, y el resto del proyecto sigue igual: las mismas 1972 pruebas de la fase verde 22, porque no se agregaron pruebas, solo verificaciones dentro de dos de ellas. Black acepta las pruebas ajustadas.
