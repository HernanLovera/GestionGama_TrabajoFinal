# Pruebas — Fase verde 18 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9), con un formulario y una dirección por paso (D-396 a D-398) |
| **Pruebas** | Todas las del proyecto; detalle de CP-761 a CP-771, CP-775 y CP-776 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_25.md](Pruebas_FRoja_Ventas_25.md) |
| **Cambio previo a esta ejecución** | Se aplicó la implementación aprobada: el método `Venta.plazo_anulacion_vigente`, el permiso `ventas.anular_venta`, el formulario `AnularVentaForm`, las cuatro vistas de `apps/ventas/views/anulacion.py` con sus direcciones, la columna "Acciones" de la lista, la ventana de la anulación, su confirmación y el detalle compartido con "Ver productos". |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1911** |
| Pasaron (`.`) | **1905** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

`manage.py check` no informa problemas y `makemigrations --check` no detecta cambios: no hace falta migrar la base.

Cobertura de `apps/ventas/forms.py`, `apps/ventas/views/anulacion.py` y `apps/ventas/views/ventas.py`: **100 %**.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-761 | 1 | PASÓ |
| CP-762 | 1 | PASÓ |
| CP-763 | 4 | PASÓ |
| CP-764 | 1 | PASÓ |
| CP-765 | 1 | PASÓ |
| CP-766 | 4 | PASÓ |
| CP-767 | 11 | PASÓ |
| CP-768 | 4 | PASÓ |
| CP-769 | 1 | PASÓ |
| CP-770 | 3 | PASÓ |
| CP-771 | 3 | PASÓ |
| CP-775 | 3 | PASÓ |
| CP-776 | 1 | PASÓ |

**Interpretación.** Pasan todos los casos de la anulación, y el resto del proyecto sigue pasando: antes eran 1867 y las 25 de la anulación fallaban. Ahora pasan las 38 ejecuciones de la anulación (34 de la pantalla, las 3 de CP-775 y la de CP-776). Las 6 omitidas son las mismas de las ejecuciones anteriores.
