# Pruebas — Fase verde 19 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9), huecos de la mutación 18 |
| **Pruebas** | Todas las del proyecto; detalle de CP-761 y CP-771 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_26.md](Pruebas_FRoja_Ventas_26.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código: solo se ajustaron las pruebas de CP-761 y CP-771. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1912** |
| Pasaron (`.`) | **1906** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Cobertura de `apps/ventas/forms.py` y `apps/ventas/views/anulacion.py`: **100 %**.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-761 (ajustado) | 1 | PASÓ |
| CP-771 (paso 4 nuevo) | 1 | PASÓ |

**Interpretación.** Los dos casos pasan, y el resto del proyecto sigue pasando: antes eran 1905, y se suma el paso 4 de CP-771. Las 6 omitidas son las mismas de las ejecuciones anteriores.
