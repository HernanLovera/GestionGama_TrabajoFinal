# Pruebas — Fase roja 36 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de inventario: el pedido del descuento por expiración en el alta (DEP-07a, D-216 a D-218) |
| **Pruebas** | `apps/inventario/tests/test_vistas_alta_producto.py` (sección 11.1: CP-100 a CP-102 y CP-111), `apps/inventario/tests/test_models.py` y `apps/descuentos/tests/` |
| **Documentos de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 11.1), [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md), [Dependencias_externas_inventario.md](Dependencias_externas_inventario.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_36.md](Pruebas_FVerde_Inventario_36.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor: CP-100 a CP-102 y CP-111 reescritos y movidos del modelo a la pantalla del alta; sin el simulador de DEP-07a en `test_models.py` (fixture `paquete_expirable` y CP-105) ni en `apps/descuentos/tests/conftest.py`, porque el modelo ya no debe avisar a descuentos. La ejecución se hizo en una copia. |

---

## 1. Método

El código anterior queda como estaba: el alta del modelo todavía llama a `solicitar_descuento_expiracion`, que lanza `NotImplementedError`, y la pantalla del alta no pide el descuento. En la copia solo se agregó una pieza vacía: el nombre `solicitar_descuento_expiracion` importado en la vista del alta (`apps/inventario/views/productos.py`), sin usarlo, para que el simulador de las pruebas tenga dónde reemplazarlo. Así cada prueba falla por su regla y no por un error de importación.

Se corrieron las pruebas del alta en pantalla, las del modelo de inventario y todas las de descuentos, que crean productos expirables con el alta del modelo.

## 2. Resumen

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 647 |
| Pasaron | 477 |
| Fallaron (incluye los que fallan al preparar los datos) | 164 |
| Omitidos | 6 |

## 3. Casos nuevos

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento[empaquetado]` | FALLÓ | `apps.inventario.models.ProductoEmpaquetado.DoesNotExist: ProductoEmpaquetado matching query does not exist.` |
| CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento[fraccionable]` | FALLÓ | `apps.inventario.models.ProductoEmpaquetado.DoesNotExist: ProductoEmpaquetado matching query does not exist.` |
| CP-101 | `test_cuando_no_se_pide_el_descuento[alta_fallida]` | PASÓ | — |
| CP-101 | `test_cuando_no_se_pide_el_descuento[no_expirable]` | PASÓ | — |
| CP-101 | `test_cuando_no_se_pide_el_descuento[sin_permiso]` | FALLÓ | `AssertionError: Expected 'solicitar_descuento_expiracion' to have been called once. Called 0 times.` |
| CP-102 | `test_falla_del_modulo_de_descuentos_despues_del_alta` | FALLÓ | `AssertionError: assert False` |
| CP-111 | `test_alta_de_un_expirable_con_el_modulo_real` | OMITIDA | — |

Fallan 4 de los 7 casos nuevos:

- **CP-100:** el alta no se completa. El modelo llama a DEP-07a dentro del alta, la llamada falla y el producto no queda registrado (D-216).
- **CP-101, sin el permiso:** la pantalla no pide el descuento.
- **CP-102:** la falla de descuentos deshace el alta, y no aparecen el producto ni el aviso (D-217).

Los casos que pasan lo hacen sin la implementación nueva:

- **CP-101, no expirable y alta fallida:** son casos de "no ocurre": la pantalla de hoy tampoco pide el descuento. Sus reglas se verifican con la mutación.
- **CP-111:** está omitida hasta el paso 9 de descuentos.

## 4. Pruebas existentes que fallan

Las pruebas que crean un producto expirable con el alta del modelo (`paquete_expirable` en inventario y las fixtures de descuentos) ya no simulan DEP-07a. Por eso fallan al preparar sus datos con `NotImplementedError`: el modelo todavía avisa a descuentos y no debería (D-216). Son 160 casos:

| Archivo | CP | Casos | Error |
|---|---|---|---|
| `descuentos/test_models` | CP-300 a CP-329, CP-332 a CP-334, CP-351, CP-369 | 63 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `descuentos/test_servicios` | CP-338, CP-340 a CP-349 | 15 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `descuentos/test_vistas_alta_plazo` | CP-374 | 5 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `descuentos/test_vistas_baja_plazo` | CP-414 | 6 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `descuentos/test_vistas_consulta_plazo` | CP-421 | 3 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `descuentos/test_vistas_descuentos` | CP-353, CP-355 a CP-358, CP-361 a CP-368 | 29 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `descuentos/test_vistas_estado_plazo` | CP-405 | 6 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `descuentos/test_vistas_modificar_plazo` | CP-390 | 9 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |
| `inventario/test_models` | CP-52, CP-103 a CP-105, CP-109, CP-122 a CP-127 | 24 | `failed on setup with "NotImplementedError: Módulo de descuentos no implementado (DEP-07a)."` |

**Próximo paso:** la implementación (el modelo deja de llamar a DEP-07a; la pantalla del alta lo pide después de registrar) y la fase verde con la suite completa (`Pruebas_FVerde_Inventario_37.md`).
