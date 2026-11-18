# IMPL-134: La aclaración "(dado de baja)" sin tachar y los valores por defecto del descuento

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Descuentos |
| **Tipo de cambio** | Corrección visual encontrada por el autor al recorrer las pantallas, sin pruebas nuevas (decisión del autor: es solo de estilos), y una decisión de documentación tras revisar el modelo contra el modelo relacional |
| **Aprobado por** | Autor del proyecto: la aclaración sin tachar (con `display: inline-block`) y documentar los valores por defecto del descuento como en inventario (D-704) |
| **Decisiones** | D-212 (completada: la aclaración no se tacha), D-705 (los valores por defecto del descuento) |
| **Pruebas** | Ninguna nueva; se aclaró el resultado esperado de CP-420 |

---

## 1. Qué se resolvió

- **El problema:** en la consulta de un descuento por plazo, la aclaración "(dado de baja)" de un producto dado de baja aparecía tachada junto con la fila. El tachado de la celda alcanza a todo el texto que tiene adentro.
- **El arreglo:** la aclaración es ahora un elemento `inline-block`, al que no llega el tachado de la celda. La fila sigue tachada, con sus precios.
- **La revisión del modelo de descuentos contra el modelo relacional:** coincide, o lo cubre una decisión que ya está en los cambios pendientes (D-148, D-164, D-410, D-701). La única diferencia eran los valores por defecto de `Descuento` (`estado_desc` "Activo" y `baja` falso), que no estaban en ninguna decisión ni en el modelo relacional: se documentan en D-705, como D-704 en inventario, sin cambiar el código.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `static/css/descuentos.css` | `.tabla-productos-desc .aclaracion` con `display: inline-block`, y un comentario que explica por qué. |
| `apps/descuentos/templates/descuentos/partials/_modal_productos_plazo.html` | El comentario del principio aclara que la aclaración no se tacha. |
| `docs/Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md` | D-212 completada y el resultado esperado de CP-420. |
| `docs/Descuentos/pruebas/PRUEBAS_descuentos_modelos.md` | D-705 y su cambio en el modelo relacional. |
| `Cambios_pendientes_documentacion.md` | El cambio de D-705 en el modelo relacional. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Pruebas de la consulta del descuento por plazo, en una copia y en el proyecto | 9 pasan. |
| Verificación manual | A cargo del autor: recargar con Ctrl+F5 y abrir la consulta de un descuento por plazo con un producto dado de baja. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_d705_tachado`.
