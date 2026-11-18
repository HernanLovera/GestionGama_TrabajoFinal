# Pruebas — Fase roja 41 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de inventario: fraccionamientos simultáneos con ventas |
| **Pruebas** | `apps/inventario/tests/test_models.py`, clase `TestFraccionamientosConVentas` (CP-632 a CP-636) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (D-341, sección 21) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_41.md](Pruebas_FVerde_Inventario_41.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

`fraccionar` descuenta y suma sobre el stock de los productos que leyó la pantalla, sin bloquearlos. Si se fracciona mientras se registra una venta del paquete o del fraccionado, se guarda el stock leído antes y la venta se pierde del stock (D-341). Se incluyó en la corrección de la carga de lotes (D-340) por decisión del autor. Corre junto con la fase roja 24 de descuentos ([Pruebas_FRoja_Descuentos_24.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_24.md)).

## 2. Ejecución

`pytest apps/descuentos/tests/test_models.py apps/inventario/tests/test_models.py`, con el código actual.

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **5** (5 CP) |
| Fallaron | **4** |
| Pasaron | **1** (CP-635) |
| Casos anteriores de los dos archivos | 443 pasan y 5 omitidos (los mismos que antes) |

| CP | Resultado | Por qué falla |
|---|---|---|
| CP-632 | Falla | La bolsa queda con stock 8 y no 7: se pierde la venta. |
| CP-633 | Falla | CEM001F queda con 100 kg y no 95: se pierde la venta. |
| CP-634 | Falla | El fraccionamiento se acepta con las 2 bolsas que había leído, aunque la venta dejó 1. |
| CP-635 | Pasa | Ver la sección 3. |
| CP-636 | Falla | La bolsa queda con stock 8 y no 7: fracciona sobre el stock leído antes. |

## 3. CP-635 pasa antes de la corrección

Al fraccionar se guarda el paquete, y guardar una fila en PostgreSQL la deja tomada hasta el final de la transacción. La venta pide el bloqueo del mismo producto (D-332), así que ya espera al fraccionamiento y después lee el stock nuevo. El caso se mantiene como protección: la corrección no tiene que romperlo.

Los otros cuatro fallan por lo que corrige D-341. Ninguno falla por un error de las pruebas.
