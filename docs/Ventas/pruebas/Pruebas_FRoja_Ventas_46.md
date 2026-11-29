# Pruebas — Fase roja 46 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/11/2026 |
| **Módulo** | Gestión de ventas (con notificaciones y auditoría): Mercado Pago real, con el QR dinámico de la API de Orders (D-1316 a D-1329) |
| **Pruebas** | Nuevas: CP-2296 a CP-2307 (`apps/ventas/tests/test_mercadopago.py`); CP-2308 a CP-2318, CP-2321 y CP-2322 (`apps/ventas/tests/test_vistas_mercadopago.py`); CP-2319 (`apps/notificaciones/tests/test_destinatarios.py`); CP-2320 (`apps/ventas/tests/test_auditoria.py`). No se cambia ni se quita ninguna prueba que ya existía. |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md), [PRUEBAS_notificaciones_destinatarios.md](../../Notificaciones/pruebas/PRUEBAS_notificaciones_destinatarios.md) y [PRUEBAS_auditoria_ventas_clientes.md](../../Auditoria/pruebas/PRUEBAS_auditoria_ventas_clientes.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_45.md](Pruebas_FRoja_Ventas_45.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 1273 a 1303, 28/11/2026): las decisiones D-1316 a D-1329, los casos CP-2296 a CP-2322, la trazabilidad, la tabla de destinatarios, lo que guarda el log del pago sin registrar y los cambios al TF. Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: los dos archivos nuevos, la clase nueva de `test_auditoria.py` y el archivo de las pruebas de destinatarios. Los hooks pasan.

**38 fallan y 22 pasan.** Fallan las 38 pruebas nuevas; las 22 que pasan son las que ya existían en el archivo de destinatarios.

Ninguna prueba se conecta a Mercado Pago: las respuestas las da `MercadoPagoSimulado`, que atiende los pedidos HTTP en el punto en que `requests` los enviaría por la red (D-1328).

## 2. Detalle

| Pruebas | Resultado | Por qué |
|---|---|---|
| CP-2296, CP-2297 | fallan | No existe `apps/ventas/mercadopago.py` (`crear_orden`, `consultar_orden`, `cancelar_orden`, `FallaMercadoPago`, `ClientePagando`). |
| CP-2298, CP-2299 | fallan | La orden no tiene `id_mercadopago` ni `qr_mercadopago`, y crearla no hace ningún pedido a Mercado Pago. |
| CP-2300 | falla | Con Mercado Pago sin responder, la orden se crea igual (no se rechaza ni queda "Cancelada"). |
| CP-2301, CP-2302, CP-2304, CP-2305 | fallan | No existe `revisar_en_mercadopago`, ni el campo `id_mercadopago`. |
| CP-2303 | falla | Vencer no le pregunta a Mercado Pago: la orden pagada queda "Vencida" en lugar de "Aprobada". |
| CP-2306 | falla | "Sin registrar" no es un estado válido de la orden. |
| CP-2307 | falla | No existe el comando `configurar_mercadopago`. |
| CP-2308, CP-2316, CP-2317, CP-2321, CP-2322 | fallan | No se crea la orden en Mercado Pago y la ventana muestra el recuadro "QR simulado" en lugar del QR. |
| CP-2309 | falla | Con Mercado Pago sin responder, la venta y la reserva siguen a la ventana del cobro en lugar de volver con el aviso. |
| CP-2310 a CP-2315, CP-2318 | fallan | La orden no tiene `id_mercadopago`: no se puede ubicar por su identificador de Mercado Pago, y la consulta, el webhook, cancelar y simular no le preguntan nada. |
| CP-2319 | falla | "Pago sin registrar" no está en la tabla de destinatarios (`KeyError`). |
| CP-2320 | falla | El webhook rechaza con 403 el aviso de Mercado Pago (sin `X-Firma`) y no queda ningún log. |
| Las demás del archivo de destinatarios | pasan | No dependen del cambio. |
