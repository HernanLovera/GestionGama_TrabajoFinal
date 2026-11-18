# IMPL-133: El estilo de la confirmación de una reserva

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Ventas (la ventana de la confirmación de una reserva) |
| **Tipo de cambio** | Corrección visual encontrada por el autor al recorrer las pantallas, sin pruebas nuevas (decisión del autor: es solo de estilos) |
| **Aprobado por** | Autor del proyecto: la franja de abajo como en la cancelación, el título arriba con el relleno de las columnas, el método de pago como en Registrar venta con 260 px de ancho máximo, y hacerlo sin pruebas |
| **Decisiones** | Ninguna nueva |
| **Pruebas** | Ninguna nueva ni modificada |

---

## 1. Qué se resolvió

- **El problema:** en la ventana de la confirmación de una reserva, el título, el método de pago, los botones y el paso del QR quedaban pegados a los bordes, y el selector del método de pago no tenía estilo. La caja de la ventana no tiene relleno propio (lo tienen las dos columnas del detalle); la clase `reserva-confirmar` del formulario no tenía estilo, y el campo usaba `modal-campo`, que solo cubre los campos de texto.
- **El arreglo:**
  - Lo de abajo (el método de pago, el cobro en efectivo y el cobro con Mercado Pago) va en una franja con relleno y la línea divisoria arriba, igual que la pregunta de la cancelación de una reserva.
  - El título queda arriba, con el mismo relleno que las columnas, alineado con "Datos de la reserva".
  - El método de pago usa el diseño del de Registrar venta (`venta-campo-bloque`: la etiqueta arriba y el selector debajo), con 260 px de ancho máximo para que no se estire por toda la ventana, y 14 px de separación con los botones.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/ventas/templates/ventas/partials/_modal_confirmar_reserva.html` | El paso del cobro con Mercado Pago, envuelto en `<div class="reserva-confirmar">`; el método de pago pasa de `modal-campo` a `venta-campo-bloque`. |
| `static/css/ventas.css` | `.reserva-confirmar` se suma a la regla de `.reserva-cancelar` (y el comentario de la sección nombra las dos ventanas); reglas nuevas `.modal-caja-venta > .modal-titulo` (el relleno del título) y `.reserva-confirmar .venta-campo-bloque` (el ancho máximo y la separación). |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Pruebas de ventas, en una copia | 738 pasan. |
| Pruebas de la confirmación y del cobro de una reserva, en el proyecto | 37 pasan (17 del modelo, 20 de las vistas). |
| Verificación manual | A cargo del autor: recargar con Ctrl+F5, abrir "Confirmar" en una reserva pendiente y recorrer el método de pago, el cobro en efectivo y el cobro con Mercado Pago. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_confirmar_reserva_estilo`.
