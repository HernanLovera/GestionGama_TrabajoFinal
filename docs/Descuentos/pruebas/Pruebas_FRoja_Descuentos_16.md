# Pruebas — Fase roja 16 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11c-1, la carga automática de los lotes al crear el descuento (CU-91, DEP-07b) |
| **Pruebas** | CP-476 a CP-482 (nuevos), CP-435 y CP-447 (activados) y CP-427, CP-429, CP-431, CP-432, CP-441, CP-442 y CP-444 (esperado corregido), en `test_servicios.py`, `test_vistas_lotes.py`, `test_vistas_alta_expiracion.py` y `test_vistas_alta_manual_expiracion.py` |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (secciones 14, 15 y 17; D-250 a D-255) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_14.md](Pruebas_FVerde_Descuentos_14.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

En una copia del proyecto se agregaron dos piezas vacías: la dirección `cargar_lotes`, que responde una página vacía, y DEP-07b, que en lugar de lanzar `NotImplementedError` devuelve `None` (nunca pide la carga). El alta automática y la manual quedan como estaban: al confirmar, recargan o siguen con el fraccionado. Corren las pruebas de los cuatro archivos tocados.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 32 |
| Pasaron | 8 |
| Fallaron | 24 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-427 | `test_confirmar_registra_el_descuento` | FALLÓ | `assert False` |
| CP-429 | `test_valores_limite_validos[cambios0]` | FALLÓ | `assert False` |
| CP-429 | `test_valores_limite_validos[cambios1]` | FALLÓ | `assert False` |
| CP-429 | `test_valores_limite_validos[cambios2]` | FALLÓ | `assert False` |
| CP-429 | `test_valores_limite_validos[cambios3]` | FALLÓ | `assert False` |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[cancelar]` | PASÓ | — |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[confirmar]` | FALLÓ | `assert False` |
| CP-432 | `test_fraccionado_que_ya_tiene_descuento` | FALLÓ | `assert False` |
| CP-435 | `test_con_stock_se_abre_la_carga_de_lotes` | FALLÓ | `assert False` |
| CP-441 | `test_confirmar_registra_el_descuento` | FALLÓ | `assert False` |
| CP-442 | `test_un_producto_con_su_descuento_dado_de_baja_admite_otro` | FALLÓ | `assert False` |
| CP-444 | `test_valores_limite_validos[cambios0]` | FALLÓ | `assert False` |
| CP-444 | `test_valores_limite_validos[cambios1]` | FALLÓ | `assert False` |
| CP-444 | `test_valores_limite_validos[cambios2]` | FALLÓ | `assert False` |
| CP-444 | `test_valores_limite_validos[cambios3]` | FALLÓ | `assert False` |
| CP-447 | `test_con_stock_se_abre_la_carga_de_lotes[empaquetado]` | FALLÓ | `assert False` |
| CP-447 | `test_con_stock_se_abre_la_carga_de_lotes[fraccionable]` | FALLÓ | `assert False` |
| CP-476 | `test_con_unidades_por_cargar_devuelve_la_ventana` | FALLÓ | `AssertionError: assert None == '/descuentos/expiracion/24/lotes/cargar/'` |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[dado_de_baja]` | PASÓ | — |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[sin_descuento]` | PASÓ | — |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[sin_permiso]` | PASÓ | — |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[todo_cargado]` | PASÓ | — |
| CP-477 | `test_la_ventana_automatica_no_se_puede_cerrar` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-478 | `test_la_ventana_sigue_siendo_automatica` | FALLÓ | `assert 'cargue las 15 unidades restantes para continuar' in ' <div class="modal-fondo"> <div class="modal-caja modal-caj…` |
| CP-479 | `test_acceso_a_la_carga_automatica[dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-479 | `test_acceso_a_la_carga_automatica[por_plazo]` | FALLÓ | `assert 'no existe' in ''` |
| CP-479 | `test_acceso_a_la_carga_automatica[sin_permiso]` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-479 | `test_acceso_a_la_carga_automatica[sin_sesion]` | FALLÓ | `assert None == '/login/?sesion_vencida=1'` |
| CP-480 | `test_confirmar_la_carga_automatica` | FALLÓ | `AssertionError: assert [(Decimal('30...026, 12, 21))] == [(Decimal('20...026, 12, 21))]` |
| CP-481 | `test_sin_el_permiso_de_cargar_lotes_sigue_como_antes[empaquetado]` | PASÓ | — |
| CP-481 | `test_sin_el_permiso_de_cargar_lotes_sigue_como_antes[fraccionable]` | PASÓ | — |
| CP-482 | `test_sin_el_permiso_de_cargar_lotes_recarga` | PASÓ | — |

Todas las fallas se deben a la regla nueva. CP-476 falla porque DEP-07b no devuelve la dirección de la carga. CP-477 a CP-480 fallan porque la ventana automática está vacía: no muestra los lotes ni la nota, no controla la sesión, el permiso ni el descuento, y no guarda. CP-427, CP-429, CP-431, CP-432, CP-435, CP-441, CP-442, CP-444 y CP-447 fallan porque, al crear el descuento de un producto con stock, la respuesta recarga o sigue con el fraccionado en lugar de llevar a la carga de sus lotes.

Pasan los casos de "no ocurre": DEP-07b sin descuento, con el descuento dado de baja, sin el permiso o con todo cargado (CP-476), y el alta sin el permiso de cargar lotes, que sigue como antes (CP-481 y CP-482). Sus reglas se verifican además con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_15.md`).
