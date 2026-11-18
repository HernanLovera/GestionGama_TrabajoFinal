# Pruebas — Fase roja 40 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de inventario: opciones controladas en la base |
| **Pruebas** | `apps/inventario/tests/test_models.py` (CP-591) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (D-328) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_40.md](Pruebas_FVerde_Inventario_40.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la revisión de huecos del módulo de ventas se encontró que Django guarda los atributos con opciones como texto común, no como el enum del modelo relacional, y que las opciones solo se controlaban en la validación: escribiendo directamente en la base, se aceptaba cualquier texto. El autor decidió corregirlo también en inventario y descuentos (D-328).

## 2. Método

Las pruebas nuevas corrieron en el proyecto, que todavía no tiene las restricciones. Se ejecutó junto con la fase roja del otro módulo, a pedido del autor.

**Ejecución:** `pytest apps/inventario/tests/test_models.py::TestIntegridad --create-db`.

## 3. Resultado

| Dato (casos de CP-591) | Cantidad |
|---|---|
| Casos ejecutados | 17 |
| Fallaron | 8 |
| Pasaron | 9 |

| Caso | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_medicion-Litros]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_medicion-]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[estado_stock-Agotado]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[estado_stock-]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_producto-Granel]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_producto-]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_medicion-Unidades]` | PASÓ | — |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_medicion-Peso]` | PASÓ | — |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[estado_stock-Sin stock]` | PASÓ | — |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[estado_stock-Stock bajo]` | PASÓ | — |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[estado_stock-Stock ideal]` | PASÓ | — |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_producto-Empaquetado]` | PASÓ | — |
| CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_producto-Fraccionado]` | PASÓ | — |
| CP-591 paso 3 | `test_la_base_rechaza_un_tipo_invalido_en_el_historial[Granel]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 3 | `test_la_base_rechaza_un_tipo_invalido_en_el_historial[]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-591 paso 4 | `test_la_base_acepta_cada_tipo_en_el_historial[Empaquetado]` | PASÓ | — |
| CP-591 paso 4 | `test_la_base_acepta_cada_tipo_en_el_historial[Fraccionado]` | PASÓ | — |

**Interpretación.** Fallan los 8 casos de valores inválidos: la base acepta el dato (`DID NOT RAISE IntegrityError`) porque no tiene la restricción. Pasan los 9 de las opciones válidas, que la base ya acepta. Ninguna prueba falla por un error propio.

**Próximo paso:** la implementación (fase verde), a aprobar por el autor.
