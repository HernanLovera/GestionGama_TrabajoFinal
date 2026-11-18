# Pruebas — Fase verde 41 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de inventario: opciones controladas en la base |
| **Pruebas** | Todas las del proyecto; detalle de CP-591 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_40.md](Pruebas_FRoja_Inventario_40.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-081, D-328): una restricción en la base por cada atributo con opciones de `Producto` (`tipo_medicion`, `estado_stock`, `tipo_producto`) y de `HistorialProducto` (`tipo_producto`), con la migración `0007_opciones_en_la_base`. Se aplicó junto con la de descuentos, a pedido del autor. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1565** |
| Pasaron (`.`) | **1558** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas.

## 2. Casos de CP-591

| Caso | Prueba | Resultado |
|---|---|---|
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_medicion-Litros]` | PASÓ |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_medicion-]` | PASÓ |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[estado_stock-Agotado]` | PASÓ |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[estado_stock-]` | PASÓ |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_producto-Granel]` | PASÓ |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_producto-]` | PASÓ |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_medicion-Unidades]` | PASÓ |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_medicion-Peso]` | PASÓ |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[estado_stock-Sin stock]` | PASÓ |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[estado_stock-Stock bajo]` | PASÓ |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[estado_stock-Stock ideal]` | PASÓ |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_producto-Empaquetado]` | PASÓ |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_producto-Fraccionado]` | PASÓ |
| CP-591 paso 3 | `test_la_base_rechaza_un_tipo_invalido_en_el_historial[Granel]` | PASÓ |
| CP-591 paso 3 | `test_la_base_rechaza_un_tipo_invalido_en_el_historial[]` | PASÓ |
| CP-591 paso 4 | `test_la_base_acepta_cada_tipo_en_el_historial[Empaquetado]` | PASÓ |
| CP-591 paso 4 | `test_la_base_acepta_cada_tipo_en_el_historial[Fraccionado]` | PASÓ |

**Interpretación.** Los 17 casos de CP-591 pasan, incluidos los que fallaban en la fase roja. Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto no cambió.
