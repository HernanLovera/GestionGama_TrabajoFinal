# Pruebas — Fase verde 17 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: corrección del registro con formularios, huecos de la mutación 16 (D-394 y D-395) |
| **Pruebas** | Todas las del proyecto; detalle de CP-693, CP-702 y CP-774 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_23.md](Pruebas_FRoja_Ventas_23.md) |
| **Cambio previo a esta ejecución** | Se aplicó el cambio aprobado de `apps/ventas/forms.py`: el comentario se guarda sin los espacios de los extremos (D-395). |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1898** |
| Pasaron (`.`) | **1867** |
| Fallaron (`F`) | **25** |
| Omitidas (`s`) | **6** |

Las 25 que fallan son, como en la fase verde 16, todas las de `apps/ventas/tests/test_vistas_anular.py` (CP-761 a CP-771): la anulación desde la pantalla (paso 9) está en pausa, con sus pruebas escritas y sin implementar. Fuera de ellas no falla ninguna.

Cobertura de `apps/ventas/forms.py` y `apps/ventas/views/registro.py`: **100 %**.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-693 (paso 3 nuevo) | 1 | PASÓ |
| CP-702 (ajustado) | 1 | PASÓ |
| CP-774 (nuevo) | 1 | PASÓ |

**Interpretación.** Los tres casos pasan, y el resto del proyecto sigue pasando: antes eran 1866, y se suma CP-774. Las 6 omitidas son las mismas de las ejecuciones anteriores.
