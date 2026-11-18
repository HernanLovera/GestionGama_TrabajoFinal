# Pruebas — Fase verde 12 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11a, pedido de la carga de lotes (DEP-07b) y vencimiento de los lotes |
| **Pruebas** | Todas las del proyecto; detalle de los casos del paso |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_13.md](Pruebas_FRoja_Descuentos_13.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-065). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1069** |
| Pasaron (`.`) | **1059** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **10** |

## 2. Casos del paso 11a

| Módulo | CP | Caso | Resultado |
|---|---|---|---|
| descuentos | CP-315 | `test_lote_invalido[lotes0-cant_unidades]` | PASÓ |
| descuentos | CP-315 | `test_lote_invalido[lotes1-cant_unidades]` | PASÓ |
| descuentos | CP-315 | `test_lote_invalido[lotes2-cant_unidades]` | PASÓ |
| descuentos | CP-315 | `test_lote_invalido[lotes3-cant_unidades]` | PASÓ |
| descuentos | CP-315 | `test_lote_invalido[lotes4-fecha_expiracion]` | PASÓ |
| descuentos | CP-315 | `test_lote_invalido[lotes5-fecha_expiracion]` | PASÓ |
| descuentos | CP-316 | `test_fecha_minima_hoy` | PASÓ |
| descuentos | CP-328 | `test_quitar_lotes_vencidos` | PASÓ |
| descuentos | CP-448 | `test_un_lote_vence_al_terminar_el_dia_de_su_fecha` | PASÓ |
| inventario | CP-103 | `test_aumento_de_stock_deja_unidades_por_cargar[fraccionado]` | PASÓ |
| inventario | CP-103 | `test_aumento_de_stock_deja_unidades_por_cargar[paquete]` | PASÓ |
| inventario | CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[fraccionado]` | PASÓ |
| inventario | CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[paquete]` | PASÓ |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[alta]` | PASÓ |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[fraccionar]` | PASÓ |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[no_expirable]` | PASÓ |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[sin_cambio_de_stock]` | PASÓ |
| inventario | CP-112 | `test_llegada_de_un_pedido_abre_la_carga_de_lotes` | OMITIDA |
| inventario | CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock[nuevo_stock0-apps.inventario.models.descontar_unidades_de_lotes]` | PASÓ |
| inventario | CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado[anterior0-nuevo0-apps.inventario.models.descontar_unidades_de_lotes]` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 13 pasan. CP-112 sigue omitida hasta implementar pedidos. El resto del proyecto no cambió.
