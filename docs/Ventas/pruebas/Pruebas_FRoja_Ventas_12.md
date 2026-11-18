# Pruebas — Fase roja 12 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: punto de contacto con inventario (paso 5) |
| **Pruebas** | `apps/ventas/tests/test_servicios.py`, clase `TestProductoEnReservaPendiente` (CP-655, CP-656); `apps/inventario/tests/test_models.py`, CP-108 (habilitada) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-349, D-350, sección 13); CP-108 en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_8.md](Pruebas_Mutacion_Ventas_8.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

`producto_en_reserva_pendiente` (DEP-03) todavía lanza `NotImplementedError`. El autor aprobó implementarlo con las reservas "Pendiente" (D-349) y no implementar el punto de contacto de CO-100 (D-350). CP-108, la integración con la baja del producto, estaba omitida hasta ahora.

## 2. Ejecución

`pytest apps/ventas/tests/test_servicios.py apps/inventario/tests/test_models.py::TestIntegracionConOtrosModulos`, con el código actual.

| Dato | Valor |
|---|---|
| Casos nuevos o habilitados | **4** (CP-655, CP-656 con 2 casos, CP-108) |
| Fallaron | **4** |
| Pasaron | **0** |
| Resto de la clase de integración | 6 pasan y 4 siguen omitidas (pedidos y proveedores) |

Las 4 fallan con `NotImplementedError: Reservas (módulo de ventas) no implementadas (DEP-03).` Ninguna falla por un error de las pruebas.
