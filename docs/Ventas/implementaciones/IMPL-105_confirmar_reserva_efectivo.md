# IMPL-105: confirmar una reserva con efectivo

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas (las reservas), con descuentos (el lote de un item), inventario (el stock) y usuarios (el permiso) |
| **Tipo de cambio** | Paso 10c del plan del módulo de ventas: decisiones, pruebas, fase roja, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07 y 08/11/2026): las decisiones (con los mensajes y la opción b del método de pago), las pruebas, la implementación, los ajustes de CP-781 y CP-980, los casos agregados por la mutación (CP-981 a CP-989, con D-514) y quitar las dos líneas de "Volver" |
| **Decisiones** | D-504 a D-508, D-512 a D-514 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-509 a D-511 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-965 a CP-972, CP-981 a CP-986 y CP-989 (modelo), CP-973 a CP-980, CP-987 y CP-988 (pantallas), nuevos; CP-781, CP-797 y CP-803, ajustados |
| **Documentación** | CU-80, CO-90 a CO-92, el DSS de CU-80, CU-126 |

---

## 1. Qué se resolvió

- **Confirmar una reserva** (CU-80) desde la pestaña de reservas: el botón Confirmar abre la ventana con el detalle de la reserva tal como se registró y el método de pago. Por ahora solo efectivo: "Mercado Pago" aparece deshabilitado hasta el paso 10d.
- **Los pasos:** Aceptar pide la confirmación del cobro (la casilla "El cobro fue efectuado", que habilita "Confirmar cobro"); Volver regresa al método; Confirmar cobro registra. Una dirección por paso, y la reserva se lee siempre de la base.
- **La venta de la reserva:** copia los items tal cual (no se recalcula), con el cliente, la relación con la reserva y, en cada item, su item de reserva; la ganancia, con el precio de compra del día. La reserva queda "Confirmada".
- **El stock:** se controla por producto y, para cada item con descuento por expiración, en su lote. Al confirmar, esos items salen de su lote; los demás, como cualquier venta, desde el lote que vence primero. Un lote que se termina actualiza su descuento y puede cancelar otras reservas.
- **Lo que impide confirmar** (que no exista, que ya no esté pendiente, que no haya stock o que haya quedado obsoleta, y entonces se cancela) se controla al abrir la ventana, al aceptar, al volver y al registrar, y se informa en la ventana de aviso.
- **Las operaciones simultáneas:** la confirmación bloquea primero los productos y después la reserva, y vuelve a controlar el estado y el stock. Dos confirmaciones, o una confirmación y una cancelación, se hacen de a una.
- **El permiso único** `ventas.gestionar_reservas` (gerente y empleado) habilita confirmar y cancelar; reemplaza a `ventas.cancelar_reserva`.
- **Mensajes y anuncio:** "Reserva RVA-… confirmada: venta VTA-… registrada con éxito.", anunciado como "Confirmación de reserva". Una falla inesperada no registra nada, se informa, se anuncia como falla y queda en el registro del sistema.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-504 | El alcance del paso. |
| D-505 | La venta de la reserva. |
| D-506 | El stock y los lotes. |
| D-507 | El resguardo de la reserva obsoleta. |
| D-508 | La confirmación en el modelo y los bloqueos. |
| D-509 | El permiso único para gestionar las reservas (cambia D-406). |
| D-510 | La ventana y sus pasos (opción b del método de pago). |
| D-511 | Los mensajes y el anuncio (con el registro de la falla, agregado por la mutación). |
| D-512 | Anular la venta de una reserva. |
| D-513 | Cómo se prueba. |
| D-514 | Cómo se prueba lo que otro usuario cambia en el medio. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 35 pruebas: 19 fallan (por lo que faltaba implementar) y 16 pasan. | [Pruebas_FRoja_Ventas_37.md](../pruebas/Pruebas_FRoja_Ventas_37.md) |
| Implementación | Verificada en una copia. La suite completa mostró CP-781 (el botón Confirmar ya pide su ventana): el autor aprobó el ajuste y un paso 3 en CP-980. | — |
| Fase verde | **2291 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_28.md](../pruebas/Pruebas_FVerde_Ventas_28.md) |
| Mutación | **66 de 95.** 25 huecos y 4 equivalentes. | [Pruebas_Mutacion_Ventas_28.md](../pruebas/Pruebas_Mutacion_Ventas_28.md) |
| Cierre | D-514, CP-981 a CP-989 y ajustes de cinco casos; se quitaron las dos líneas de "Volver" (V11). | — |
| Fase verde | **2300 pasan, 6 omitidas, ninguna falla** (CP-989, con su archivo). | [Pruebas_FVerde_Ventas_29.md](../pruebas/Pruebas_FVerde_Ventas_29.md) |
| Mutación | **91 de 95.** V11 dejó de existir; M05, M09 y V07, equivalentes. | [Pruebas_Mutacion_Ventas_29.md](../pruebas/Pruebas_Mutacion_Ventas_29.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | **En `Reserva`:** `controlar_estado`, `controlar_stock`, `controlar_confirmacion` y `confirmar`.<br>**`Venta.guardar_venta`** recibe el cliente y la reserva. |
| `apps/descuentos/models.py` | `DescPorExpiracion.descontar_del_lote`: descuenta de un lote en particular. |
| `apps/ventas/forms.py` | `ConfirmarReservaForm`: el método de pago y la casilla del cobro. |
| `apps/ventas/views/reservas.py` | **Las cuatro vistas** de la confirmación, con `ventana_de_confirmacion` y `reserva_a_confirmar`.<br>**`reserva_a_cancelar` pasa a ser `reserva_a_gestionar`**, con el permiso único. |
| `apps/ventas/urls.py` | Las cuatro direcciones. |
| `apps/usuarios/servicios.py` | El permiso `ventas.gestionar_reservas`. |
| `_tabla_reservas.html` | El botón Confirmar pide su ventana; los dos botones aparecen solo con el permiso. |
| `_modal_confirmar_reserva.html` | **Nuevo:** la ventana, con sus dos pasos. |
| Pruebas | **Nuevas:** `apps/ventas/tests/test_confirmar_reserva.py` y `test_vistas_confirmar_reserva.py`.<br>**Ajustadas:** `conftest.py` (los datos de las reservas de las promociones), `test_vistas_cancelar_reserva.py` (CP-797 y CP-803) y `test_vistas_reservas.py` (CP-781). |

No hay cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: confirmar una reserva desde la pestaña de reservas (con efectivo) y ver la venta en la lista de ventas, el stock y, si tenía un lote, el lote. |

## 6. Para tener en cuenta

- **Siguiente:** el paso 10d, confirmar una reserva cobrando con Mercado Pago; habilita la opción hoy deshabilitada en la ventana.
