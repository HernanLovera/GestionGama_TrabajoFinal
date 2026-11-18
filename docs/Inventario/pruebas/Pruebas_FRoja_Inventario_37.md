# Pruebas — Fase roja 37 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: historial de cambios del producto (CU-121) |
| **Pruebas** | `apps/inventario/tests/test_historial.py` (CP-537 a CP-549) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (sección 20; D-282 a D-288) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_37.md](Pruebas_FVerde_Inventario_37.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

En una copia del proyecto se agregó como pieza vacía el modelo `HistorialProducto` (con su migración), sin que ninguna operación registre entradas. El resto del inventario quedó como estaba.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 19 |
| Pasaron | 0 |
| Fallaron | 19 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-537 | `test_el_alta_registra_el_estado_inicial` | FALLÓ | `ValueError: not enough values to unpack (expected 1, got 0)` |
| CP-538 | `test_el_alta_de_un_fraccionable_registra_los_dos` | FALLÓ | `assert 0 == 1` |
| CP-539 | `test_modificar_registra_el_estado_nuevo[nombre]` | FALLÓ | `ValueError: not enough values to unpack (expected 2, got 0)` |
| CP-539 | `test_modificar_registra_el_estado_nuevo[precio]` | FALLÓ | `ValueError: not enough values to unpack (expected 2, got 0)` |
| CP-539 | `test_modificar_registra_el_estado_nuevo[reposicion]` | FALLÓ | `ValueError: not enough values to unpack (expected 2, got 0)` |
| CP-540 | `test_modificar_una_clasificacion_registra_el_nombre` | FALLÓ | `IndexError: list index out of range` |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[marca]` | FALLÓ | `assert 0 == 2` |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[nombre]` | FALLÓ | `assert 0 == 2` |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[precio]` | FALLÓ | `assert 0 == 2` |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[reposicion]` | FALLÓ | `assert 0 == 2` |
| CP-542 | `test_modificar_sin_cambios_no_registra` | FALLÓ | `assert 0 == 1` |
| CP-543 | `test_modificar_el_umbral_registra` | FALLÓ | `IndexError: list index out of range` |
| CP-544 | `test_modificar_el_fraccionado_registra_solo_el_fraccionado` | FALLÓ | `assert 0 == 1` |
| CP-545 | `test_modificar_la_formula_registra_los_precios_que_cambian` | FALLÓ | `ValueError: not enough values to unpack (expected 2, got 0)` |
| CP-546 | `test_el_stock_y_la_baja_no_se_registran` | FALLÓ | `assert 0 == 1` |
| CP-547 | `test_si_falla_el_registro_no_se_guarda_nada` | FALLÓ | `Failed: DID NOT RAISE DatabaseError` |
| CP-548 | `test_la_baja_conserva_el_historial` | FALLÓ | `assert 0 == 2` |
| CP-549 | `test_poblar_inventario_registra_el_alta_de_cada_producto` | FALLÓ | `AssertionError: HRM0008` |
| CP-550 | `test_el_historial_se_consulta_en_el_admin` | FALLÓ | `KeyError: <class 'apps.inventario.models.HistorialProducto'>` |

Todas las fallas se deben a la regla nueva: ninguna operación registra entradas. Fallan también los casos de "no se registra" (sin cambios, el stock y la baja), porque esperan la entrada del alta, y el de la falla del registro, porque sin registro no hay nada que falle.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Inventario_38.md`).
