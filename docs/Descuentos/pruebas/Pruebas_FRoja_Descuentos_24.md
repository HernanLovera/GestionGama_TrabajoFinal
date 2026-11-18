# Pruebas — Fase roja 24 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes con ventas simultáneas |
| **Pruebas** | `apps/descuentos/tests/test_models.py`, clase `TestCargaDeLotesConVentas` (CP-629 a CP-631) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-340, sección 25) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_22.md](Pruebas_FVerde_Descuentos_22.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

`asociar_lotes` compara los lotes con el stock del producto sin bloquearlo y con el producto que tiene en memoria. Si se confirma una carga mientras se registra una venta del producto, los lotes pueden quedar sumando más que el stock (D-340). Corrección acordada al cerrar el paso 2 del módulo de ventas (IMPL-082). Corre junto con la fase roja 41 de inventario ([Pruebas_FRoja_Inventario_41.md](../../Inventario/pruebas/Pruebas_FRoja_Inventario_41.md)).

## 2. Ejecución

`pytest apps/descuentos/tests/test_models.py apps/inventario/tests/test_models.py`, con el código actual.

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **3** (3 CP) |
| Fallaron | **3** |
| Pasaron | **0** |
| Casos anteriores de los dos archivos | 443 pasan y 5 omitidos (los mismos que antes) |

| CP | Resultado | Por qué falla |
|---|---|---|
| CP-629 | Falla | La carga espera, pero solo porque la venta tiene tomados los lotes; después se acepta y deja un lote de 30 con el stock en 25. |
| CP-630 | Falla | La venta no espera a la carga por el producto: el descuento de sus 5 unidades se pierde y quedan lotes de 10 y 20 (30) con el stock en 25. |
| CP-631 | Falla | La carga compara con el stock del producto que el descuento tenía en memoria (30) y se acepta (`DID NOT RAISE`). |

Las tres fallan por lo que corrige D-340. Ninguna falla por un error de las pruebas.
