# IMPL-104: la cancelación automática de las reservas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas (las reservas), con descuentos (la baja y la desactivación), clientes (el correo) e inventario (la venta) |
| **Tipo de cambio** | Paso 10b del plan del módulo de ventas: decisiones, pruebas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07 y 08/11/2026): las decisiones (con los textos de los correos y el nombre de la revisión), las pruebas, la implementación con sus funciones nuevas, el ajuste de CP-788 y los casos agregados por la mutación (CP-963 y CP-964) |
| **Decisiones** | D-494 a D-501 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-502 (en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md)); D-503 (en [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-948 a CP-960, CP-963 y CP-964 (modelo de ventas), CP-958 y CP-959 (pantallas de ventas), CP-961 y CP-962 (descuentos), nuevos; CP-788, ajustado |
| **Documentación** | CU-126, CU-81 (paso 5), CU-89, CU-99 |

---

## 1. Qué se resolvió

- **La cancelación automática:** una reserva pendiente se cancela sola cuando el descuento de sus items deja de estar vigente. Una reserva tiene items de un solo descuento: el de la promoción de su enlace.
  - **Plazo:** termina su período.
  - **Expiración:** ya no existe el lote del item, o quedó fuera de la anticipación.
  - **Lo que no cancela:** las unidades apartadas por una orden de Mercado Pago pendiente siguen contando como su lote, así que una orden que después se cancela no cancela la reserva. Bajar las unidades de un lote o cambiar el porcentaje tampoco la cancela.
- **El aviso:** cada cancelación se anuncia ("Cancelación automática de reserva", con la razón) y se le envía un correo al cliente cuando se confirma la operación.
- **La cancelación manual** (CU-81, paso 5) también envía el correo, que había quedado pendiente en el paso 10a.
- **Si el correo falla,** la cancelación se mantiene y se avisa solo al gerente que contacte al cliente de forma manual.
- **Dónde se revisa,** dentro de la misma transacción: la tarea diaria, quitar lotes vencidos (también los que quita una venta al armarse), cargar lotes, modificar una expiración, una venta (de un empaquetado o de un fraccionado), fraccionar y aprobar una orden de Mercado Pago.
- **El orden de los bloqueos** en todo el sistema: primero los productos, después la reserva.
- **En descuentos:**
  - no se puede dar de baja un descuento ni desactivar un plazo mientras esté aplicado en una reserva pendiente;
  - la pantalla lo informa como un rechazo: un aviso directo al tocar la baja y el mensaje del rechazo al confirmar. Antes se mostraba como si fuera una falla.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-494 | El alcance del paso, con el correo de la cancelación manual. |
| D-495 | Cuándo una reserva queda obsoleta (con lo apartado por órdenes pendientes). |
| D-496 | `cancelar_reservas_obsoletas` y el anuncio. |
| D-497 | Dónde se revisa. |
| D-498 | El orden de los bloqueos. |
| D-499 | Los correos (textos del autor) y su falla (solo para el gerente). |
| D-500 | La razón no se guarda en la reserva. |
| D-501 | Cómo se prueba. |
| D-502 | La baja y la desactivación con reservas pendientes. |
| D-503 | La pantalla de descuentos. |

**El autor corrigió durante el paso:**
- el nombre de la revisión;
- que una orden de Mercado Pago no puede cancelar una reserva si después la orden se cancela;
- que un plazo no se modifica en fechas ni en productos, y que una reserva tiene un solo descuento. A raíz de esto se quitaron del documento los casos y textos que suponían lo contrario.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Ventas: el archivo no cargaba (17 pruebas). Descuentos: 4 fallan y 1 pasa (regresión). | [Pruebas_FRoja_Ventas_35.md](../pruebas/Pruebas_FRoja_Ventas_35.md), [Pruebas_FRoja_Descuentos_30.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_30.md) |
| Implementación | Verificada en una copia. La suite completa mostró que CP-788 desactivaba un descuento aplicado en una reserva pendiente: el autor aprobó cambiarle el porcentaje en su lugar. | — |
| Fase verde | **2272 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_26.md](../pruebas/Pruebas_FVerde_Ventas_26.md), [Pruebas_FVerde_Descuentos_29.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_29.md) |
| Mutación | **26 de 28.** I02 (la venta de un fraccionado) y D03 (quitar los lotes vencidos), huecos. | [Pruebas_Mutacion_Ventas_26.md](../pruebas/Pruebas_Mutacion_Ventas_26.md) |
| Cierre | CP-963 y CP-964, con su fase roja con los mutantes. | [Pruebas_FRoja_Ventas_36.md](../pruebas/Pruebas_FRoja_Ventas_36.md) |
| Fase verde | **54 pasan** (las del paso y las de la pestaña de reservas). | [Pruebas_FVerde_Ventas_27.md](../pruebas/Pruebas_FVerde_Ventas_27.md) |
| Mutación | **28 de 28.** | [Pruebas_Mutacion_Ventas_27.md](../pruebas/Pruebas_Mutacion_Ventas_27.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/servicios.py` | **Funciones nuevas:** `cancelar_reservas_obsoletas` y `descuento_en_reserva_pendiente`.<br>**Sus funciones de apoyo:** `lotes_apartados` y `descuento_obsoleto`. |
| `apps/ventas/models.py` | Aprobar una orden de Mercado Pago revisa las reservas. |
| `apps/ventas/views/reservas.py` | La cancelación manual pide el correo al cliente. |
| `apps/clientes/servicios.py` y `apps/clientes/tasks.py` | `notificar_cancelacion_reserva` y la tarea `enviar_cancelacion_reserva`. |
| `apps/descuentos/models.py` | **Nuevo:** `controlar_baja` (lo usan la baja y la pantalla).<br>**Rechazo:** de la baja y de la desactivación con reservas pendientes.<br>**Revisión:** cargar lotes, modificar una expiración y quitar lotes vencidos revisan las reservas.<br>**Función que llama a ventas:** `cancelar_reservas_obsoletas`. |
| `apps/descuentos/servicios.py` | Fraccionar revisa las reservas. |
| `apps/descuentos/tasks.py` | La tarea diaria revisa las reservas al final. |
| `apps/descuentos/views/plazo.py` y `expiracion.py` | La baja abre el aviso del rechazo y, al confirmar, muestra el rechazo como tal. |
| `apps/inventario/models.py` | La venta de un producto (empaquetado o fraccionado) que descuenta lotes revisa las reservas. |
| Pruebas | **Nuevas:** `apps/ventas/tests/test_cancelacion_automatica.py` y `apps/descuentos/tests/test_reservas_pendientes.py`.<br>**Ajustada:** `apps/ventas/tests/test_vistas_reservas.py` (CP-788). |

No hay cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (en una copia). |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor, con el worker de Celery corriendo:<br>• cancelar a mano una reserva de un cliente con un correo real, y ver el correo;<br>• intentar dar de baja o desactivar un descuento con una reserva pendiente, y ver el aviso. |

## 6. Para tener en cuenta

- **Siguiente:** el paso 10c, confirmar una reserva cobrando en efectivo. Seguirá el orden de los bloqueos de D-498 y usará el permiso único `ventas.gestionar_reservas`, que reemplaza a `ventas.cancelar_reserva` (respuesta del autor del 07/11/2026).
