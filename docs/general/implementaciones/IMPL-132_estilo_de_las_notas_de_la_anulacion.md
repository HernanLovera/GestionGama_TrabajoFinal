# IMPL-132: El estilo de las notas de la anulación

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Ventas (la ventana de la anulación de una venta) |
| **Tipo de cambio** | Corrección visual encontrada por el autor al recorrer las pantallas, sin pruebas nuevas (decisión del autor: es solo de estilos) |
| **Aprobado por** | Autor del proyecto: usar el mismo diseño que los campos de Registrar venta, la regla nueva `.venta-anular form`, quitar la regla que sobraba y hacerlo sin pruebas |
| **Decisiones** | Ninguna nueva |
| **Pruebas** | Ninguna nueva ni modificada |

---

## 1. Qué se resolvió

- **El problema:** en la ventana de la anulación, el campo de las notas no tenía estilo (se veía con el del navegador). Los campos usaban `modal-campo-ancho`, cuyo estilo cubre los campos de una línea y los desplegables, pero no los de varias líneas.
- **El arreglo:** la razón y las notas usan el diseño de los campos de Registrar venta (`venta-campo-bloque`: la etiqueta arriba y el campo a todo el ancho), que ya cubre los dos tipos de campo. Como en Registrar venta la separación entre los campos la da la columna que los contiene, el formulario de la anulación la tiene ahora con la misma medida (14 px).

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/ventas/templates/ventas/partials/_modal_anular_venta.html` | Los dos campos pasan de `modal-campo modal-campo-ancho` a `venta-campo-bloque`. |
| `static/css/ventas.css` | Nueva regla `.venta-anular form` (columna con 14 px de separación); se quita `.venta-anular textarea { resize: vertical; }`, que `venta-campo-bloque` ya incluye. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Pruebas de ventas, en una copia | 738 pasan. |
| Pruebas que tocan la anulación, en el proyecto | 147 pasan. |
| Verificación manual | A cargo del autor: abrir "Anular" en una venta (recargando con Ctrl+F5) y ver la razón y las notas con el estilo de los demás campos. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_anular_estilo`.
