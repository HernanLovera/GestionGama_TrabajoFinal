# IMPL-090: cobrar con Mercado Pago (pasarela simulada)

| | |
|---|---|
| **Fecha** | 29/10/2026 |
| **Módulo** | Gestión de ventas (modelo, vistas, plantillas y tarea programada), con sus puntos de contacto en inventario y descuentos |
| **Tipo de cambio** | Paso 8 del plan del módulo: decisiones, pruebas nuevas, fase roja, implementación (fase verde), migración de la base real y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026 y 29/10/2026): decisiones, pruebas, implementación, los elementos nuevos y la migración de la base real |
| **Decisiones** | D-366 a D-373 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-374 (en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)); D-375 (en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md)); D-376 a D-382 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-713 a CP-733 y CP-759 a CP-760 (modelo, secciones 15 a 18); CP-734 a CP-737 (inventario); CP-738 a CP-740 (descuentos); CP-741 a CP-758 (pantallas, sección 8); CP-691 y CP-698 ajustados; CP-742 ajustado después de la mutación 14 |
| **Documentación** | CU-76 (secuencia alternativa 6 y excepción 10); RF-12; RNF-17; DSS `confirmarPago(precio_total)` |

---

## 1. Qué se resolvió

Mercado Pago ya se puede elegir al registrar una venta. La pasarela todavía es simulada:

- **Al confirmar con Mercado Pago se crea una orden de pago** con lo que se cobra y se **aparta el stock**, y también lo descontado de cada lote. Mientras el cliente paga, nadie más puede vender esas unidades.
- **La ventana muestra el QR simulado**, con el total y la hora en que vence, y consulta el estado de la orden cada 3 segundos. Con la pasarela simulada aparecen los botones "Simular pago aprobado" y "Simular pago rechazado"; siempre está "Cancelar el cobro".
- **Pago aprobado:** se registra la venta con los precios de la orden, aunque hayan cambiado durante la espera, y no se vuelve a descontar el stock. La pantalla se recarga con "Venta VTA-… registrada con éxito." y se anuncia "Total $ X con Mercado Pago".
- **Rechazo, cancelación o vencimiento:** a los 5 minutos la orden vence. En los tres casos el stock y los lotes vuelven, y la ventana regresa a la carga con lo cargado, Mercado Pago y el comentario, con el aviso que corresponde.
- **El resultado lo avisa la pasarela por el webhook**, que no tiene sesión. Por eso cada aviso viene firmado con una clave secreta. Un aviso sin la firma correcta se rechaza y queda en el log. Del aviso solo se toma la orden y el resultado: el monto y los productos salen siempre de la orden guardada.
- **El vencimiento no depende de Celery.** Una tarea lo hace cada minuto, pero además cada operación que usa el stock o los lotes vence primero las órdenes pasadas de plazo: armar una venta, crear una orden, consultar el estado, la baja, el fraccionado, el listado del inventario y la carga de lotes. El vencimiento nunca espera: si una orden o un producto está bloqueado, lo saltea y lo vence la llamada siguiente.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-366 | La tabla `OrdenPago`, temporal y fuera del modelo relacional. En el paso 12 (Mercado Pago real) se revisa si queda. |
| D-367 | `OrdenPago.crear`: bloquea los productos, arma la venta con todos sus controles y aparta el stock y los lotes. |
| D-368 | `aprobar`: registra la venta con los items de la orden; una orden que ya no está pendiente o venció se rechaza sin registrar. |
| D-369 | `Venta.guardar_venta`: la parte de `registrar` que guarda la venta, compartida con la aprobación. |
| D-370 | `terminar`: rechazar, cancelar o vencer devuelve el stock y los lotes. |
| D-371 | Plazo de 5 minutos (`MERCADOPAGO_PLAZO_MINUTOS`), vencimiento sin esperar y tarea cada minuto. |
| D-372 | `producto_en_cobro_pendiente` y `vencer_cobros_pendientes`, para inventario y descuentos. |
| D-373 | Las operaciones simultáneas del cobro, probadas con dos conexiones. |
| D-374 | La baja bloquea el producto antes de controlar y se rechaza si está en un cobro pendiente. |
| D-375 | `devolver_unidades_a_lotes`: devuelve lo descontado al descuento por expiración vigente. |
| D-376 | Mercado Pago en la ventana del registro: la orden y el QR simulado. |
| D-377 | El resultado del cobro en la ventana. |
| D-378 | El webhook: firma HMAC-SHA256 con `MERCADOPAGO_WEBHOOK_SECRET`, comparada en tiempo constante; sin clave configurada se rechaza todo. |
| D-379 | La pasarela simulada (`PASARELA_SIMULADA`) y sus botones. |
| D-380 | Consultar, cancelar y simular piden el permiso y solo actúan sobre una orden del mismo cajero. |
| D-381 | El anuncio "Total $ X con Mercado Pago". |
| D-382 | Una falla inesperada al aprobar deja la orden pendiente. |

**En la revisión, el autor:**
- pidió que nunca quede una venta cobrada sin registrar: por eso se aparta el stock al crear la orden y se registra con los precios de la orden;
- aceptó que la reposición automática empiece al apartar el stock, aunque después la orden no se apruebe;
- pidió no depender de que Celery corra, y que también la carga de lotes venza antes las órdenes;
- eligió la clave secreta del webhook en lugar del access token;
- aprobó los elementos nuevos: `OrdenPago` con `items_de_la_orden`, `Venta.guardar_venta`, `CAMPOS_ITEM`, `NO_PENDIENTE`, `views/cobro.py` con `procesar_aviso`, `orden_del_cajero` y `segun_el_estado`, `ventana_de_cobro`, los parámetros nuevos de `ventana_de_carga`, `pasarela.py`, `tasks.py` y los estilos del QR en `modales.css`;
- pidió usar `CAMPOS_ITEM` directamente en la vista, sin el alias `CAMPOS`;
- aprobó los casos que cierran los huecos de la mutación 14 (CP-759, CP-760 y el ajuste de CP-742).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 99 ejecuciones: 94 fallan y 5 pasan (CP-698 ajustado, que protege que un método desconocido se siga rechazando). | [Pruebas_FRoja_Ventas_17.md](../pruebas/Pruebas_FRoja_Ventas_17.md) |
| Implementación | Verificada en una copia (1862 pasan) y aprobada. CP-736 encontró una falla que ya existía en la baja (sección 6). | — |
| Base real | Respaldo `respaldos/gamagestion_antes_orden_pago_20261029.dump` y migración `ventas.0003_orden_pago` (tabla nueva). | — |
| Fase verde | **1862 pasan, 0 fallan, 6 omitidas.** Cobertura de `views/cobro.py` y `views/registro.py`: 100 %. | [Pruebas_FVerde_Ventas_14.md](../pruebas/Pruebas_FVerde_Ventas_14.md) |
| Mutación | **97 de 105 detectadas.** O22 es equivalente; las otras siete muestran huecos de las pruebas (O06, O19, R04, T04, T06, T08 y T09). | [Pruebas_Mutacion_Ventas_14.md](../pruebas/Pruebas_Mutacion_Ventas_14.md) |
| Fase roja de los casos agregados | Aprobados por el autor: CP-759 (comentario vacío de la orden), CP-760 (cancelar mientras se vende el mismo producto) y CP-742 ajustado (el resumen de la ventana, el total del QR y lo que envían la consulta y los botones). Cada prueba falla con su camino roto. | [Pruebas_FRoja_Ventas_18.md](../pruebas/Pruebas_FRoja_Ventas_18.md) |
| Fase verde | **1864 pasan, 0 fallan, 6 omitidas.** | [Pruebas_FVerde_Ventas_15.md](../pruebas/Pruebas_FVerde_Ventas_15.md) |
| Mutación | **104 de 105 detectadas**; la restante (O22) es equivalente. | [Pruebas_Mutacion_Ventas_15.md](../pruebas/Pruebas_Mutacion_Ventas_15.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `OrdenPago` (estados, datos, reglas, `crear`, `items_de_la_orden`, `aprobar`, `terminar`, `vencer_pendientes`), `CAMPOS_ITEM` y `NO_PENDIENTE`. `Venta.guardar_venta`, que ahora usa `registrar`. `Venta.armar` vence primero las órdenes pasadas de plazo. |
| `apps/ventas/migrations/0003_orden_pago.py` (nuevo) | La tabla de las órdenes de pago. |
| `apps/ventas/servicios.py` | `producto_en_cobro_pendiente` y `vencer_cobros_pendientes`. |
| `apps/ventas/tasks.py` (nuevo) | La tarea `vencer_ordenes_de_pago`. |
| `apps/ventas/pasarela.py` (nuevo) | `firmar_aviso` y `firma_valida`. |
| `apps/ventas/views/cobro.py` (nuevo) | Las vistas `estado_cobro`, `cancelar_cobro`, `simular_pago` y `aviso_pasarela` (el webhook), con `procesar_aviso`, `orden_del_cajero` y `segun_el_estado`. |
| `apps/ventas/views/registro.py` | "Confirmar venta" con Mercado Pago crea la orden y muestra `ventana_de_cobro`. `ventana_de_carga` recibe el método y el comentario al volver de un cobro. |
| `apps/ventas/views/__init__.py`, `apps/ventas/urls.py` | Las cuatro direcciones nuevas (`/ventas/registrar/cobro/…` y `/ventas/pasarela/aviso/`). |
| `apps/ventas/templates/ventas/partials/` | `_modal_registrar_venta.html`: Mercado Pago habilitado. `_modal_confirmar_venta.html`: el QR simulado, la consulta cada 3 segundos y los botones, en lugar de la casilla. |
| `static/css/modales.css` | Los estilos del QR simulado. |
| `config/settings/base.py` | `PASARELA_SIMULADA`, `MERCADOPAGO_WEBHOOK_SECRET`, `MERCADOPAGO_PLAZO_MINUTOS` y la tarea cada minuto. |
| `apps/inventario/models.py` | La baja bloquea el producto y su fraccionado, lee el stock de la base y controla los cobros pendientes. La baja y el fraccionado vencen antes las órdenes. |
| `apps/inventario/views/inventario.py` | El listado vence antes las órdenes. |
| `apps/descuentos/servicios.py`, `apps/descuentos/models.py` | `devolver_unidades_a_lotes`; la carga de lotes vence antes las órdenes. |
| Pruebas | `apps/ventas/tests/test_orden_pago.py` y `test_vistas_cobro.py` (nuevos); CP-691 y CP-698 en `test_vistas_registro.py`; clases nuevas en `apps/inventario/tests/test_models.py`, `test_vistas_inventario.py` y `apps/descuentos/tests/test_servicios.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1864 pasan, 0 fallan, 6 omitidas.** |
| Base real | Migrada (`ventas.0003_orden_pago`), con respaldo previo. |
| Verificación manual | A cargo del autor. Antes hay que agregar `MERCADOPAGO_WEBHOOK_SECRET` al `.env` con cualquier texto secreto: sin esa clave el webhook rechaza todos los avisos, y los botones de la simulación no tienen efecto. Luego: elegir Mercado Pago, ver el QR y la hora de vencimiento, simular el pago aprobado y el rechazado, cancelar el cobro, y esperar los 5 minutos del vencimiento. |

## 6. Para tener en cuenta

- **Falla que existía antes, corregida.** `dar_baja` guardaba el stock leído antes de empezar. Si en el medio una venta o una orden vencida cambiaba el stock, la baja lo pisaba con el valor viejo. Ahora lo lee de la base después de bloquear el producto.
- **La reposición puede iniciarse por un cobro que después no se aprueba.** Lo aceptó el autor.
- **Para el paso 12 (Mercado Pago real)** se revisan la permanencia de `OrdenPago` en el modelo relacional, el formato de la firma de Mercado Pago (las funciones de `pasarela.py` se adaptan) y los botones de la simulación, que se apagan con `PASARELA_SIMULADA`.
- **Cambios a la documentación del TF:** CU-76 (la orden de pago, el QR y el vencimiento) y la tabla `OrdenPago` si queda en el paso 12.
