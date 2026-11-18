# Pruebas — Fase roja 13 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11a, pedido de la carga de lotes (DEP-07b, D-234) y vencimiento de los lotes (D-235) |
| **Pruebas** | `apps/inventario/tests/test_models.py` (CP-103 a CP-105, CP-112 y CP-126) y `apps/descuentos/tests/test_models.py` (CP-315, CP-316, CP-328 y CP-448) |
| **Documentos de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md), [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md), [Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_11.md](Pruebas_FVerde_Descuentos_11.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor: los casos indicados reescritos o nuevos, sin el simulador de DEP-07b en las pruebas del modelo de inventario ni en `apps/descuentos/tests/conftest.py`. La ejecución se hizo en una copia. |

---

## 1. Método

El código queda como estaba: el modelo de inventario todavía llama a `solicitar_carga_de_lotes` (que lanza `NotImplementedError`) cuando aumenta el stock de un expirable, un lote no puede vencer hoy y la eliminación de los vencidos incluye los del día. No hizo falta ninguna pieza vacía. Se corrieron las pruebas del modelo de inventario y todas las de descuentos.

## 2. Resultado

En total se ejecutaron 668 casos: 655 pasan, 6 fallan y 7 están omitidos. Los que fallan son todos del paso.

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 20 |
| Pasaron | 13 |
| Fallaron | 6 |
| Omitidos | 1 |

| Módulo | CP | Caso | Resultado | Error obtenido |
|---|---|---|---|---|
| descuentos | CP-315 | `test_lote_invalido[lotes0-cant_unidades]` | PASÓ | — |
| descuentos | CP-315 | `test_lote_invalido[lotes1-cant_unidades]` | PASÓ | — |
| descuentos | CP-315 | `test_lote_invalido[lotes2-cant_unidades]` | PASÓ | — |
| descuentos | CP-315 | `test_lote_invalido[lotes3-cant_unidades]` | PASÓ | — |
| descuentos | CP-315 | `test_lote_invalido[lotes4-fecha_expiracion]` | PASÓ | — |
| descuentos | CP-315 | `test_lote_invalido[lotes5-fecha_expiracion]` | PASÓ | — |
| descuentos | CP-316 | `test_fecha_minima_hoy` | FALLÓ | `django.core.exceptions.ValidationError: {'fecha_expiracion': ['La fecha de vencimiento debe ser como mínimo mañana.']}` |
| descuentos | CP-328 | `test_quitar_lotes_vencidos` | FALLÓ | `AssertionError: assert [(Decimal('15...026, 12, 17))] == [(Decimal('10...026, 12, 17))]` |
| descuentos | CP-448 | `test_un_lote_vence_al_terminar_el_dia_de_su_fecha` | FALLÓ | `assert 25 == 0` |
| inventario | CP-103 | `test_aumento_de_stock_deja_unidades_por_cargar[fraccionado]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07b).` |
| inventario | CP-103 | `test_aumento_de_stock_deja_unidades_por_cargar[paquete]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07b).` |
| inventario | CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[fraccionado]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07b).` |
| inventario | CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[paquete]` | PASÓ | — |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[alta]` | PASÓ | — |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[fraccionar]` | PASÓ | — |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[no_expirable]` | PASÓ | — |
| inventario | CP-105 | `test_operaciones_que_no_ajustan_lotes[sin_cambio_de_stock]` | PASÓ | — |
| inventario | CP-112 | `test_llegada_de_un_pedido_abre_la_carga_de_lotes` | OMITIDA | — |
| inventario | CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock[nuevo_stock0-apps.inventario.models.descontar_unidades_de_lotes]` | PASÓ | — |
| inventario | CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado[anterior0-nuevo0-apps.inventario.models.descontar_unidades_de_lotes]` | PASÓ | — |

Fallan por su regla: el aumento de stock todavía avisa a descuentos (CP-103 y el caso del fraccionado de CP-104, que aumenta su stock antes de disminuirlo; D-234), un lote que vence hoy se rechaza (CP-316), y el lote del día se elimina y uno vencido sigue contando (CP-328 y CP-448; D-235).

Los que pasan sin la implementación nueva verifican lo que no cambia: el descuento de los lotes al disminuir el stock (CP-104, CP-105, CP-126) y los lotes inválidos (CP-315, que ya no incluye la fecha de hoy). CP-112 (integración con pedidos) está omitida.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_12.md`).
