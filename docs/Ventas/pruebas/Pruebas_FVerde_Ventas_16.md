# Pruebas — Fase verde 16 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: corrección del registro, los controles pasan a formularios (D-390 a D-393) |
| **Pruebas** | Todas las del proyecto; detalle de los casos ajustados y nuevos del registro |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_22.md](Pruebas_FRoja_Ventas_22.md) |
| **Cambio previo a esta ejecución** | Se aplicó la implementación aprobada: `apps/ventas/forms.py` (nuevo), `apps/ventas/views/registro.py`, `_modal_registrar_venta.html` y `_modal_confirmar_venta.html`. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1897** |
| Pasaron (`.`) | **1866** |
| Fallaron (`F`) | **25** |
| Omitidas (`s`) | **6** |

Las 25 que fallan son todas las de `apps/ventas/tests/test_vistas_anular.py` (CP-761 a CP-771): la anulación desde la pantalla (paso 9) quedó en pausa para hacer esta corrección, con sus pruebas escritas y sin implementar, como registra [Pruebas_FRoja_Ventas_20.md](Pruebas_FRoja_Ventas_20.md). Fallan por el mismo motivo que en esa fase roja. Fuera de ellas no falla ninguna.

Cobertura de `apps/ventas/forms.py` y `apps/ventas/views/registro.py`: **100 %**.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-691 (ajustado) | 1 | PASÓ |
| CP-695 (ajustado) | 5 | PASÓ |
| CP-697 | 3 | PASÓ |
| CP-698 (ajustado) | 5 | PASÓ |
| CP-699 (ajustado) | 1 | PASÓ |
| CP-701 (ajustado) | 1 | PASÓ |
| CP-704 (ajustado) | 1 | PASÓ |
| CP-705 | 2 | PASÓ |
| CP-709 (ajustado, pasos 3 y 4 nuevos) | 1 | PASÓ |
| CP-710 | 7 | PASÓ |
| CP-712 (ajustado) | 1 | PASÓ |
| CP-743 (ajustado) | 3 | PASÓ |
| CP-772 (nuevo) | 1 | PASÓ |
| CP-773 (nuevo) | 1 | PASÓ |

**Interpretación.** Los casos ajustados y los nuevos pasan. CP-697, CP-705 y CP-710 (lo cargado roto y el comprobante alterado o vencido, D-391) no cambiaron y siguen pasando con los formularios. El resto del proyecto también sigue pasando: antes eran 1864, y se suman CP-772 y CP-773. Las 6 omitidas son las mismas de las ejecuciones anteriores.
