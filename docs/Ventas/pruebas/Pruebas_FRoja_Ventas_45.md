# Pruebas — Fase roja 45 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 27/11/2026 |
| **Módulo** | Gestión de ventas (con inventario y auditoría): la orden de pago que aparta de forma pasiva (D-1301 a D-1315) |
| **Pruebas** | Nuevas: CP-2284 a CP-2294 (`apps/ventas/tests/test_orden_pasiva.py`). Adaptadas: CP-713, CP-716 a CP-718, CP-721 a CP-732 (`test_orden_pago.py`); CP-990, CP-992, CP-994, CP-995 y CP-1008 (`test_cobro_reserva.py`); CP-1673 (`test_reserva_pasiva.py`); CP-1662 (`test_cancelacion_automatica.py`); CP-742, CP-745, CP-746, CP-753, CP-755 y CP-756 (`test_vistas_cobro.py`); CP-1000, CP-1004 y CP-756 paso 4 (`test_vistas_cobro_reserva.py`); CP-2081 (`test_auditoria.py`); CP-508, CP-740, CP-1315 y CP-1316 (`apps/inventario/tests/test_lotes.py`); CP-735 y CP-736 (`apps/inventario/tests/test_models.py`); CP-737 (`apps/inventario/tests/test_vistas_inventario.py`). Quitadas: CP-738, CP-739 y CP-1021. |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md), [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md), [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) y [PRUEBAS_auditoria_ventas_clientes.md](../../Auditoria/pruebas/PRUEBAS_auditoria_ventas_clientes.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_44.md](Pruebas_FRoja_Ventas_44.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 1260 a 1268, 27/11/2026): las decisiones D-1301 a D-1315, los casos, la trazabilidad y los cambios al TF (en `Extras/Cambios_pendientes_documentacion4.md`), y las pruebas con sus nombres. Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: los once archivos de pruebas que cubren el cambio. Los hooks pasan.

**Dos archivos no cargan**, como se esperaba, y cortan la ejecución:
- `test_orden_pago.py`: `cannot import name 'unidades_en_cobro' from 'apps.ventas.servicios'`.
- `test_orden_pasiva.py`: `cannot import name 'ItemOrdenPago' from 'apps.ventas.models'`.

Corridos los otros nueve: **32 fallan y 550 pasan.**

## 2. Detalle

| Pruebas | Resultado | Por qué |
|---|---|---|
| `test_orden_pago.py` (CP-713 a CP-733, CP-760) | no cargan | No existe `unidades_en_cobro`. |
| `test_orden_pasiva.py` (CP-2284 a CP-2294) | no cargan | No existen `ItemOrdenPago` ni `LoteOrdenPago`. |
| CP-990, CP-992, CP-994, CP-995, CP-1008 | fallan | La orden de la reserva descuenta el stock y los lotes al crearse (TOR001 28 en lugar de 30; el lote del 12/11 desaparece) y sus items son una lista JSON (`'list' object has no attribute 'exists'`). |
| CP-1673 | falla | La orden baja el stock a 2 y el mensaje no nombra lo que está en cobro. |
| CP-1662 | falla | La reserva con un cobro en curso deja de contar como reservada. |
| CP-742, CP-745, CP-753, CP-755, CP-756 (pantallas) | fallan | TOR001 queda con 38 (o 37) al crear la orden, en lugar de seguir con 40. |
| CP-1000, CP-1004, CP-756 paso 4 | fallan | TOR001 queda con 28 al crear la orden de la reserva, en lugar de seguir con 30. |
| CP-2081 | falla | El log de la venta muestra "55.00" antes (el stock más lo apartado) en lugar del stock que había al aprobar ("50.00"). |
| CP-740, CP-736 (fraccionar), CP-735 (la baja espera) | fallan | La orden descuenta el stock y los lotes al crearse. |
| CP-737 | falla | La pantalla de inventario muestra 38 mientras la orden está pendiente. |
| CP-746, CP-508, CP-1315, CP-1316 y las demás de los nueve archivos | pasan | El resultado no depende del cambio, o lo que se quitó de la prueba ya no se ejecuta. |
