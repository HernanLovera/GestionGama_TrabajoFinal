# Pruebas — Fase roja 17 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: el cobro con Mercado Pago con la pasarela simulada (paso 8), con sus puntos de contacto en inventario y descuentos |
| **Pruebas** | `apps/ventas/tests/test_orden_pago.py` (CP-713 a CP-733); `apps/ventas/tests/test_vistas_cobro.py` (CP-741 a CP-758); `apps/ventas/tests/test_vistas_registro.py` (CP-691 y CP-698, ajustados); `apps/inventario/tests/test_models.py`, clases `TestCobrosPendientes` y `TestBajaYOrdenSimultaneas` (CP-734 a CP-736); `apps/inventario/tests/test_vistas_inventario.py`, clase `TestStockDeLasOrdenesVencidas` (CP-737); `apps/descuentos/tests/test_servicios.py`, clases `TestDevolverUnidadesALotes` y `TestCargaDeLotesConOrdenesVencidas` (CP-738 a CP-740) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-366 a D-373, secciones 15 a 18); [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-376 a D-382, sección 8); [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (D-374, sección 22); [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) (sección 22); [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) (D-375, sección 26) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_13.md](Pruebas_Mutacion_Ventas_13.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. Además, las pruebas y el texto de CP-691 (Mercado Pago ya no está deshabilitado) y de CP-698 (el paso de Mercado Pago pasa a ser un método que no existe). |

---

## 1. Motivo

Mercado Pago todavía no se puede elegir. El autor aprobó el cobro con la pasarela simulada:
- la orden de pago, que aparta el stock y los lotes (D-366, D-367);
- registrar con lo cobrado al aprobar (D-368, D-369);
- devolver el stock y los lotes al rechazar, cancelar o vencer (D-370, D-375);
- el vencimiento sin depender de Celery (D-371);
- la baja que bloquea el producto (D-374);
- la ventana con el QR, el webhook firmado y la simulación (D-376 a D-382).

## 2. Ejecución

Los archivos de prueba importan nombres que todavía no existen (`OrdenPago`, `producto_en_cobro_pendiente`, `devolver_unidades_a_lotes`), así que con el código actual pytest ni siquiera los puede cargar (error de importación en los seis archivos). Para ver cada prueba por separado, se corrieron en una **copia** del proyecto con esos tres nombres definidos vacíos (`None`), sin ninguna implementación. El proyecto no se modificó.

| Dato | Valor |
|---|---|
| Ejecuciones | **99** (46 CP nuevos y 2 ajustados) |
| Fallaron | **94** (40 fallas y 54 errores al preparar la prueba) |
| Pasaron | **5** (CP-698, explicado abajo) |

| Pruebas | Ejecuciones | Fallan | Por qué |
|---|---|---|---|
| CP-713 a CP-733 (orden de pago) | 44 | 44 | `OrdenPago` no existe (las que crean la orden en su preparación fallan ahí); la tarea `vencer_ordenes_de_pago` no existe y no está programada. |
| CP-741 a CP-758 (cobro en la ventana y webhook) | 40 | 40 | Mercado Pago está deshabilitado y la confirmación lo rechaza (Mercado Pago todavía no está disponible.); la orden no existe; las direcciones `estado_cobro`, `cancelar_cobro`, `simular_pago` y `aviso_pasarela` no existen. |
| CP-734 a CP-737 (inventario) | 6 | 6 | La orden no existe, así que no se puede crear ni vencer, y la baja no controla los cobros pendientes. |
| CP-738 a CP-740 (descuentos) | 3 | 3 | `devolver_unidades_a_lotes` no existe y la carga de lotes no vence las órdenes. |
| CP-691 (ajustado) | 1 | 1 | Mercado Pago sigue deshabilitado en la ventana. |
| CP-698 (ajustado) | 5 | 0 | Pasa: el paso ajustado confirma con un método que no existe (&quot;Debito&quot;), y el control actual ya lo rechaza con Seleccione un método de pago. El ajuste solo quita el paso que dependía de que Mercado Pago estuviera deshabilitado; protege que, al habilitarlo, siga rechazándose un método desconocido. |

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar (el nombre vacío, una dirección inexistente o Mercado Pago deshabilitado). Ninguna prueba falla por un error propio.
