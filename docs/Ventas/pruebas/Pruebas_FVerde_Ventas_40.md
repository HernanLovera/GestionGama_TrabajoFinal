# Pruebas — Fase verde 40 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/11/2026 |
| **Módulo** | Gestión de ventas (con notificaciones y auditoría): Mercado Pago real, con el QR dinámico de la API de Orders (D-1316 a D-1329) |
| **Pruebas** | Todas las del proyecto; detalle de las de [Pruebas_FRoja_Ventas_46.md](Pruebas_FRoja_Ventas_46.md) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md), [PRUEBAS_notificaciones_destinatarios.md](../../Notificaciones/pruebas/PRUEBAS_notificaciones_destinatarios.md) y [PRUEBAS_auditoria_ventas_clientes.md](../../Auditoria/pruebas/PRUEBAS_auditoria_ventas_clientes.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_46.md](Pruebas_FRoja_Ventas_46.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (28/11/2026, con sus nombres): `apps/ventas/mercadopago.py` (nuevo); en `OrdenPago`, `id_mercadopago`, `qr_mercadopago`, el estado "Sin registrar", `crear_en_mercadopago` y `aprobar(confirmado_por_mercadopago=...)`; el vencimiento que antes le pregunta a Mercado Pago; el webhook con el aviso de Mercado Pago (`AvisoMercadoPagoForm`); la consulta cada 3 segundos, cancelar y simular con Mercado Pago, en la venta y en la reserva; el QR real en las dos ventanas (`segno`); la operación "Pago sin registrar" en la auditoría y en la tabla de destinatarios; el comando `configurar_mercadopago`; `MERCADOPAGO_ACCESS_TOKEN` y `MERCADOPAGO_CAJA`, con el token vacío en la configuración de las pruebas. La migración `apps/ventas/migrations/0009_mercadopago_real.py`, aplicada en la base local con la autorización del autor, después de respaldarla (`respaldos/gamagestion_antes_mercadopago_real_20261128.dump`); la base tenía una orden de pago, ninguna pendiente. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios apps/notificaciones` (2345 pasan) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1920 pasan).

**4265 pasan, ninguna falla y ninguna omitida.** Los hooks de pre-commit pasan; `check` no encuentra problemas y `makemigrations --check` no encuentra cambios.

## 2. Lo que pasó antes

Una primera corrida de la suite, con la implementación, tuvo dos fallas, y antes, en las pruebas nuevas, dos pruebas mal armadas:

- **Un error de la implementación, corregido:** al confirmar una venta con un error de stock (que viene por producto), el control de la falla de Mercado Pago buscaba una lista de errores que ese error no tiene, y la confirmación respondía 500. Se corrigió en la venta y en la reserva.
- **La prueba de cierre de la auditoría (CP-2138)**, que controla que cada operación con log tenga su caso: se agregó "Pago sin registrar" con su caso, CP-2320.
- **CP-2314 y CP-2315, paso 4** ("Mercado Pago no responde"): la prueba simulaba que fallaba la cancelación, pero no la consulta que el sistema hace después; ahora fallan las dos.
- **CP-2227** (ninguna operación fuera de la tabla de destinatarios): la tabla de la prueba suma "Pago sin registrar", como la sección 4 del documento.

## 3. Detalle

| Pruebas | Resultado |
|---|---|
| CP-2296 a CP-2307 (`test_mercadopago.py`) | pasan |
| CP-2308 a CP-2318, CP-2321 y CP-2322 (`test_vistas_mercadopago.py`) | pasan |
| CP-2319 (`test_destinatarios.py`) y CP-2320 (`test_auditoria.py`) | pasan |
| CP-2138 y CP-2227 | pasan |
| Las demás del proyecto | pasan |
