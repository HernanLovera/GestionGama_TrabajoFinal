# IMPL-106: confirmar una reserva con Mercado Pago

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas (las reservas y el cobro con Mercado Pago) |
| **Tipo de cambio** | Paso 10d del plan del módulo de ventas: decisiones, pruebas, fase roja, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (08/11/2026): las decisiones (con el dato `reserva` de la orden y volver al cobro en curso), las pruebas, los elementos nuevos de la implementación, la restricción de `OrdenCajeroForm` con CP-1007, el nombre `ventana_de_confirmacion_mp`, la implementación, la migración de la base real y los casos agregados por la mutación (CP-1008 a CP-1011 y los ajustes) |
| **Decisiones** | D-515 a D-521 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-522 a D-525, con D-489 y D-510 anotadas (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-990 a CP-998 y CP-1008 a CP-1010 (modelo), CP-999 a CP-1007 y CP-1011 (pantallas), nuevos; CP-974 y CP-975, ajustados |
| **Documentación** | CU-80 (secuencia alternativa 6 y excepción 6), CO-91, CO-92, RNF-17 |

---

## 1. Qué se resolvió

- **Confirmar una reserva con Mercado Pago** (CU-80, secuencia alternativa 6). En la ventana de la confirmación, "Mercado Pago" se puede elegir. Aceptar con Mercado Pago crea la orden de pago de la reserva y muestra el QR, como en la venta común: la consulta del estado cada 3 segundos, la simulación y "Cancelar el cobro". No hay casilla del cobro: lo confirma la pasarela.
- **La orden de una reserva:** guarda la reserva (dato nuevo). Copia los items y el total de la reserva y aparta el stock: los items con descuento por expiración, de su lote; los demás, desde el que vence primero. Hace los mismos controles que la confirmación con efectivo, con el mismo orden de bloqueos.
- **Mientras la orden espera:** la reserva no se puede confirmar con efectivo, cancelar ni recibir otra orden ("La reserva tiene un cobro con Mercado Pago en curso."). La revisión automática la saltea. Una orden pasada de plazo se vence antes de controlarlo.
- **El pago aprobado** (webhook o simulación) registra la venta de la reserva como en el paso 10c, con Mercado Pago, sin volver a descontar el stock. La reserva queda "Confirmada" y se revisan las otras. Se anuncia "Confirmación de reserva".
- **Rechazo, vencimiento y cancelación:** devuelven el stock y los lotes; la reserva sigue pendiente. La ventana vuelve al método de pago con el aviso, después de controlar otra vez la reserva.
- **Volver al cobro en curso:** si el usuario cerró la ventana, "Confirmar" reabre el cobro de su orden. Otro usuario ve el aviso del cobro en curso.
- **La venta común no cambia,** pero sus direcciones del cobro ya no aceptan la orden de una reserva.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-515 | El alcance del paso. |
| D-516 | La orden de pago de una reserva (el dato `reserva`). |
| D-517 | Los controles y lo apartado al crear la orden. |
| D-518 | Mientras la orden espera. |
| D-519 | La aprobación. |
| D-520 | Rechazo, vencimiento y cancelación (CU-80 excepción 6: es la reserva la que sigue pendiente). |
| D-521 | Cómo se prueba. |
| D-522 | La ventana con Mercado Pago (cambia D-510). |
| D-523 | Volver a la ventana del cobro. |
| D-524 | El resultado en la ventana y las direcciones. |
| D-525 | Anuncio y fallas. |
| D-489 (anotada) | `OrdenCajeroForm` recibe la reserva. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 29 pruebas: 21 fallan (por lo que faltaba implementar) y 8 pasan. | [Pruebas_FRoja_Ventas_38.md](../pruebas/Pruebas_FRoja_Ventas_38.md) |
| Implementación | Verificada en una copia. CP-994 mostró que la prueba usaba un producto con el stock viejo en memoria: se corrigió la prueba. CP-1007 se comprobó en la copia sin la restricción (falla) y con ella (pasa). | — |
| Fase verde | **2320 pasan, 6 omitidas, ninguna falla.** Base real migrada con respaldo. | [Pruebas_FVerde_Ventas_30.md](../pruebas/Pruebas_FVerde_Ventas_30.md) |
| Mutación | **63 de 77.** 13 huecos y 1 equivalente. | [Pruebas_Mutacion_Ventas_30.md](../pruebas/Pruebas_Mutacion_Ventas_30.md) |
| Cierre | CP-1008 a CP-1011 y pasos agregados a cinco casos; cada prueba falla con su mutante. | [Pruebas_Mutacion_Ventas_31.md](../pruebas/Pruebas_Mutacion_Ventas_31.md) |
| Fase verde | **2325 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_31.md](../pruebas/Pruebas_FVerde_Ventas_31.md) |
| Mutación | **76 de 77.** A01, equivalente. | [Pruebas_Mutacion_Ventas_31.md](../pruebas/Pruebas_Mutacion_Ventas_31.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | **En `Reserva`:** `orden_pendiente`; `registrar_venta` y `apartar_stock` (los usan también la confirmación con efectivo y la aprobación); el control del cobro en curso en `controlar_estado`, que usa ahora `cancelar`.<br>**En `OrdenPago`:** el dato `reserva`; `crear_de_reserva`; `aprobar` registra la venta de la reserva. |
| `apps/ventas/migrations/0006_orden_pago_reserva.py` | **Nuevo:** agrega `reserva` a la orden de pago. |
| `apps/ventas/servicios.py` | La revisión de las reservas saltea las que tienen un cobro en curso. |
| `apps/ventas/forms.py` | `ConfirmarReservaForm` acepta Mercado Pago (con la casilla, solo efectivo). `OrdenCajeroForm` recibe la reserva. |
| `apps/ventas/views/cobro.py` | `aprobar_y_anunciar`: aprueba y anuncia según sea una venta común o una reserva. |
| `apps/ventas/views/reservas.py` | `reserva_a_gestionar` informa el cobro en curso. Confirmar reabre el cobro propio. Aceptar con Mercado Pago crea la orden. Las vistas `estado_cobro_reserva`, `cancelar_cobro_reserva` y `simular_pago_reserva`, con `ventana_de_confirmacion_mp` y `resultado_del_cobro`. |
| `apps/ventas/urls.py` | Las tres direcciones del cobro de la reserva. |
| `_modal_confirmar_reserva.html` | "Mercado Pago" habilitado, el aviso del cobro y la ventana del QR. |
| Pruebas | **Nuevas:** `apps/ventas/tests/test_cobro_reserva.py` y `test_vistas_cobro_reserva.py`.<br>**Ajustada:** `test_vistas_confirmar_reserva.py` (CP-974 y CP-975). |

**Base de datos:** se agregó la columna `reserva` a la orden de pago (migración `ventas.0006`). La base real se migró con el permiso del autor, con respaldo previo en `respaldos/gamagestion_antes_orden_pago_reserva_20261108.dump`.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: confirmar una reserva con Mercado Pago, con la simulación aprobada y la rechazada; cerrar la ventana durante el cobro y volver a tocar Confirmar; ver la venta, el stock y la reserva. |

## 6. Para tener en cuenta

- **Pendiente para más adelante** (anotado por pedido del autor): `ProductoEmpaquetado.modificar` guarda el stock que el objeto tenía en memoria. Si otra operación cambia el stock en ese instante, la pisa. Lo mostró la prueba de CP-994.
- **Siguiente:** con el paso 10d termina el paso 10 del plan. Siguen el paso 11 (herramientas: admin, permisos y datos de prueba) y el paso 12 (adaptador real de Mercado Pago, opcional).
