# Pruebas — Fase verde 25 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes por fecha, el hueco de la mutación 24 |
| **Pruebas** | Todas las del proyecto; detalle de CP-805 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_26.md](Pruebas_FRoja_Descuentos_26.md) |
| **Cambio previo a esta ejecución** | CP-805 ajustado, con la aprobación del autor (07/11/2026): verifica también lo que devuelve la carga. El código del sistema no cambió. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1986** |
| Pasaron (`.`) | **1980** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-805 (ajustado) | 1 | PASÓ |

**Interpretación.** La prueba ajustada pasa con el sistema tal como está, y el resto del proyecto sigue igual: las mismas 1980 pruebas de la fase verde 24, porque solo se agregó una verificación dentro de una prueba. Corrió al mismo tiempo que la mutación 25, por eso tardó más que otras veces.
