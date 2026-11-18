# Pruebas — Fase verde 21 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: la pestaña de reservas (paso 9b), huecos de la mutación 20 |
| **Pruebas** | Todas las del proyecto; detalle de CP-661 y CP-790 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_29.md](Pruebas_FRoja_Ventas_29.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código: solo se ajustaron las pruebas de CP-661 y CP-790. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1952** |
| Pasaron (`.`) | **1946** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Cobertura de `apps/ventas/forms.py` y `apps/ventas/views/ventas.py`: **100 %**.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-661 (el título y el campo oculto de la pestaña) | 1 | PASÓ |
| CP-790 (la dirección de la ventana) | 1 | PASÓ |

**Interpretación.** Los dos casos pasan y el resto del proyecto sigue pasando. La cantidad no cambia (1946), porque se reforzaron dos pruebas que ya existían. Las 6 omitidas son las mismas de las ejecuciones anteriores. Con esta fase quedan aprobados CP-575, CP-661 y CP-777 a CP-791.
