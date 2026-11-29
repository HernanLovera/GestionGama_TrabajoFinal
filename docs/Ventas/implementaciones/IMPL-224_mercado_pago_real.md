# IMPL-224: Mercado Pago real, con el QR dinámico

| | |
|---|---|
| **Fecha** | 28/11/2026 |
| **Módulos** | Ventas, con notificaciones y auditoría |
| **Tipo de cambio** | Pedido del autor, con TDD, en un solo paso (los pasos 2 a 6 del plan, respuesta 1287): decisiones, casos, pruebas, fase roja, implementación con migración (fase verde) y mutación |
| **Aprobado por** | Autor del proyecto (28/11/2026): el pedido y las respuestas 1273 a 1305 (API de Orders con QR dinámico; `segno`; el comando `configurar_mercadopago`; el sistema no devuelve dinero; la simulación se mantiene y cancela la orden en Mercado Pago; `requests` sin SDK; solo credenciales de prueba; la misma dirección del webhook; preguntarle a Mercado Pago en vez de creerle al aviso; la consulta cada 3 segundos; sin token, el QR simulado; el estado "Sin registrar"; los datos de ejemplo de la sucursal y la caja; las variables nuevas); las decisiones D-1316 a D-1329 y sus correcciones; los casos y las pruebas; la implementación con sus nombres y la migración; el refuerzo de la prueba de CP-2309 (1305) |
| **Decisiones** | D-1316 a D-1319, D-1321 y D-1324 a D-1329 ([PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-1320, D-1322 y D-1323 ([PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | Nuevas: CP-2296 a CP-2307 (`apps/ventas/tests/test_mercadopago.py`); CP-2308 a CP-2318, CP-2321 y CP-2322 (`apps/ventas/tests/test_vistas_mercadopago.py`); CP-2319 (`apps/notificaciones/tests/test_destinatarios.py`); CP-2320 (`apps/ventas/tests/test_auditoria.py`). Con un dato más: CP-2138 y CP-2227 (la operación nueva). |
| **Cambios al TF** | [Cambios_pendientes_documentacion4.md](../../../../Extras/Cambios_pendientes_documentacion4.md), sección 3 |

---

## 1. Qué se resolvió

- **El cobro con Mercado Pago crea la orden en Mercado Pago** (API de Orders, QR dinámico, en la caja `GAMA001CAJA1`) y la ventana muestra su QR real, que se paga con la cuenta compradora de prueba. Si Mercado Pago no la crea, la orden del sistema se cancela y se vuelve con el aviso. Vale para la venta común y para la confirmación de una reserva.
- **Nada de lo que dice un aviso se cree:** el webhook toma solo el identificador de la orden y le pregunta su estado a Mercado Pago con el token (los avisos de Código QR no se pueden validar con la clave secreta). La consulta de la ventana cada 3 segundos también le pregunta, así que el cobro termina aunque el aviso no llegue (también en la PC, adonde Mercado Pago no puede avisar).
- **Cancelar y simular primero cancelan en Mercado Pago;** si el cliente está pagando o Mercado Pago no responde, no se cancela ni se simula y la ventana lo avisa. Antes de vencer una orden se le pregunta a Mercado Pago: si ya está pagada, se aprueba.
- **El pago que no se puede registrar** (falta stock, la orden ya no estaba pendiente, o la referencia o el monto no coinciden) deja la orden "Sin registrar" y se anuncia una sola vez como "Pago sin registrar", al cajero y al gerente, con su log. El sistema no devuelve dinero: el gerente lo hace desde el panel de Mercado Pago si corresponde.
- **Sin el token, todo sigue como antes**, con el QR simulado; los botones de la simulación siguen con `PASARELA_SIMULADA`.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/ventas/mercadopago.py` | Nuevo: los pedidos a Mercado Pago (`pedir_a_mercadopago`, `crear_orden`, `consultar_orden`, `cancelar_orden`, `FallaMercadoPago`, `ClientePagando`), el QR en SVG (`qr_en_svg`) y lo que se hace con lo que responde (`revisar_en_mercadopago`, `segun_mercadopago`, `registrar_el_pago`, `dejar_sin_registrar`, `antes_de_vencer`, `cancelar_en_mercadopago`, `en_mercadopago`). |
| `apps/ventas/models.py` | `OrdenPago`: `id_mercadopago`, `qr_mercadopago`, el estado "Sin registrar", `crear_en_mercadopago`, `aprobar(confirmado_por_mercadopago=...)` y el vencimiento que pregunta antes. |
| `apps/ventas/views/cobro.py`, `registro.py` y `reservas.py`; `forms.py` | El webhook con el aviso de Mercado Pago (`AvisoMercadoPagoForm`, `datos_del_aviso`, `procesar_aviso_mercadopago`); la consulta, cancelar y simular con Mercado Pago; los avisos (`aviso_sin_registrar`); el QR en las dos ventanas. |
| Plantillas de las dos ventanas y `static/css/modales.css` | El QR real (fondo blanco, también con el tema oscuro) y el aviso en la ventana del cobro de la reserva. |
| `apps/ventas/auditoria.py`, `apps/auditoria/servicios.py`, `apps/notificaciones/destinatarios.py` | "Pago sin registrar": su log (`de_la_orden`) y sus destinatarios. |
| `apps/ventas/management/commands/configurar_mercadopago.py` | Nuevo: crea la sucursal y la caja de ejemplo. |
| `config/settings/base.py` y `pruebas.py`; `requirements.txt` | `MERCADOPAGO_ACCESS_TOKEN` y `MERCADOPAGO_CAJA`; el token vacío en las pruebas; `segno==1.6.6`. |
| `apps/ventas/migrations/0009_mercadopago_real.py` | Nueva. Aplicada en la base local con respaldo (`respaldos/gamagestion_antes_mercadopago_real_20261128.dump`); la base tenía una orden, ninguna pendiente. |
| Pruebas | Los dos archivos nuevos y los agregados en `test_auditoria.py`, `test_destinatarios.py` y `test_cobertura.py`. |
| Documentos | Las decisiones, los casos y la trazabilidad de los cuatro documentos de pruebas; `docs/modelo_relacional.dbml`; `.env.example`; `Extras/README.md`; `Extras/Cambios_pendientes_documentacion4.md`. |

## 3. Registros

- [Pruebas_FRoja_Ventas_46.md](../pruebas/Pruebas_FRoja_Ventas_46.md): 38 fallan (todas las nuevas) y 22 pasan.
- [Pruebas_FVerde_Ventas_40.md](../pruebas/Pruebas_FVerde_Ventas_40.md): suite completa, 4265 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Ventas_41.md](../pruebas/Pruebas_Mutacion_Ventas_41.md): 44 de 44 detectados (A09, con la prueba de CP-2309 reforzada).

## 4. Para tener en cuenta

- **Para usar el QR en la PC:** correr una vez `python manage.py configurar_mercadopago` (con el token ya cargado en el `.env`); crea la caja `GAMA001CAJA1` en la cuenta de prueba. Sin eso, Mercado Pago rechaza la orden ("la caja no existe") y el cobro vuelve con el aviso.
- **Al desplegar (paso siguiente del plan):** cargar `MERCADOPAGO_ACCESS_TOKEN`, `MERCADOPAGO_CAJA` y `MERCADOPAGO_WEBHOOK_SECRET` en el `.env` del servidor; `pip install -r requirements.txt` (`segno`); aplicar la migración con respaldo; y la prueba real, escaneando el QR con la cuenta compradora de prueba. El comando no hace falta de nuevo: la caja ya existe en la cuenta.
- **Lo que no se pudo confirmar en la documentación de Mercado Pago** (se verá en la prueba real): si una caja admite una sola orden activa a la vez, y el código exacto de la respuesta al cancelar una orden ya pagada (el sistema, ante cualquier error que no sea "cliente pagando", le pregunta a Mercado Pago el estado).
- **El manual de usuario** se actualiza después del despliegue (respuesta 1302).
- **Corrección después de cerrar el paso (28/11/2026, respuesta 1306):** en la primera prueba del autor con el QR real, Mercado Pago rechazó la creación con 400 `required_properties` (`missing properties: '$.transactions'`): la orden tiene que llevar el pago que se espera, `transactions.payments` con el monto, que la documentación mostraba en el ejemplo sin marcarlo como obligatorio. Comprobado con un pedido de prueba (la orden de prueba creada se canceló enseguida). Se corrigió `crear_orden`; CP-2296 suma ese dato y su prueba lo controla, y `MercadoPagoSimulado` rechaza, como Mercado Pago, una orden sin él. Las pruebas de Mercado Pago pasan (38) y los hooks también. Las órdenes de prueba de Mercado Pago tienen identificadores que empiezan con `ORDTST` (32 caracteres), dentro de los 40 del campo.
- **Verificación manual:** a cargo del autor.
