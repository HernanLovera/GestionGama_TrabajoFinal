# Pruebas — Limpieza 1 — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de ventas: limpieza de los casos de prueba (D-916, D-917) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) |
| **Motivo** | Pedido del autor (respuestas 240 a 247, 17/11/2026), con los criterios de inventario y descuentos: se quitan los casos que otro ya cubre, los repetidos o muy similares (si al sacar uno y agregar un paso al que queda no se pierde nada) y los insignificantes o solo estéticos. |
| **Cambios en el proyecto** | Solo pruebas y documentos; el código del sistema no cambia (no hay IMPL). Antes de aplicarlo, el autor aprobó el diff de la copia. |

---

## 1. Casos que se quitan, con su prueba

| Caso | Por qué | Lo cubre ahora |
|---|---|---|
| CP-741 | Mercado Pago se puede elegir en el registro | CP-691 |
| CP-999 | Mercado Pago se puede elegir en la confirmación de una reserva | CP-974 |
| CP-973 | El botón Confirmar y el permiso | CP-781 |
| CP-637 | La entrada del historial con sus datos | CP-640 |
| CP-653 | Anular con una venta leída antes | CP-654, paso 5 (ahora también verifica el mensaje) |
| CP-673 | Las consultas no modifican ni se anuncian: no es suficientemente significativo | — |
| CP-947 | La consulta cada 3 segundos sin la pantalla de carga: solo estético | — |

Además, CP-571 deja sus pasos del porcentaje -1 y 100, que prueba CP-585.

## 2. Casos que pasan a ser pasos de otro

| Caso que sale | Pasa a | Qué agrega al que queda |
|---|---|---|
| CP-566 | CP-567 | El primer código, sin ventas ni reservas |
| CP-617 | CP-615 | Cada venta registrada toma el código siguiente |
| CP-590 | CP-578 | No se borra el descuento de un item de la reserva |
| CP-624 | CP-623 | Los items mostrados alterados, con el mismo total |
| CP-643 | CP-623 | La venta rechazada no deja entradas en el historial |
| CP-641 | CP-616 | La entrada del historial conserva los datos |
| CP-759 | CP-713 | El comentario vacío de la orden se guarda nulo |
| CP-963 | CP-950 | La venta de un fraccionado que termina un lote |
| CP-955 | CP-960 | Revisar dos veces no repite la cancelación |
| CP-1014 | CP-1012 | El detalle de una venta y de una reserva en el admin |
| CP-797 | CP-781 | Sin el permiso, no aparecen los botones |
| CP-743 | CP-698 | Los mismos controles con Mercado Pago |
| CP-710 | CP-697 | Lo cargado roto en las demás operaciones |
| CP-1312 | CP-697 | Lo cargado con una cantidad fuera de rango |
| CP-944 | CP-756 | La clave de la orden que no se puede leer |
| CP-1007 | CP-756 | La orden de una reserva desde el cobro de la venta común |
| CP-958 | CP-800 | El correo al cliente |
| CP-987 | CP-977 | Aceptar y Volver vuelven a controlar la reserva |
| CP-1011 | CP-988 | La reserva cambia al crear la orden de Mercado Pago |
| CP-943 | CP-707 | La ventana de cancelar con el método y el comentario controlados |
| CP-941 | CP-696 | Quitar un código que no está cargado o alterado |
| CP-945 | CP-748 | Un resultado desconocido en la simulación cuenta como rechazado |
| CP-946 | CP-755 | Una orden o un estado alterados en el aviso de la pasarela |

Las pruebas de los casos que pasan a ser pasos se quedan donde estaban; su docstring nombra ahora el caso y los pasos que cubren. Quedan separados, por decisión del autor, CP-589 y CP-574, y los pares de validación y base, de modelo y armado, de dato inválido y valor límite, y los de cada lista o dirección.

## 3. Ejecución

En el proyecto, los 13 archivos de pruebas que cambian (`test_admin.py`, `test_cancelacion_automatica.py`, `test_models.py`, `test_orden_pago.py`, `test_registro.py` y `test_vistas_{cancelar_reserva,cobro,cobro_reserva,confirmar_reserva,pautas,registro,reservas,ventas}.py`):

**642 pasan, 0 fallan.** Los hooks de pre-commit pasan sobre los archivos de pruebas.
