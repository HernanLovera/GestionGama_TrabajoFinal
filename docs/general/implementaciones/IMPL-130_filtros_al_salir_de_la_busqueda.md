# IMPL-130: Los filtros no se vuelven a enviar al salir de la búsqueda

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Inventario, clientes, usuarios, descuentos y ventas (las pantallas con búsqueda por texto) |
| **Tipo de cambio** | Corrección encontrada por el autor al recorrer las pantallas, sin pruebas nuevas (decisión del autor: es un comportamiento del navegador, que las pruebas no ejecutan) |
| **Aprobado por** | Autor del proyecto: el arreglo en las cinco pantallas, el cambio de `keyup` a `input` para no perder pegar, autocompletar ni la cruz del campo, y hacerlo sin pruebas |
| **Decisiones** | Ninguna nueva: corrige la forma en que las pantallas aplicaban sus filtros |
| **Pruebas** | Ninguna nueva ni modificada |

---

## 1. Qué se resolvió

- **El problema (inventario, y el mismo armado en las otras pantallas):** al buscar por texto y hacer clic por primera vez en un producto para desplegarlo, la tabla parecía cargar y no se desplegaba nada; recién el segundo clic funcionaba. El formulario de los filtros se enviaba también con el evento `change`, pensado para los desplegables; pero el campo de texto también lo dispara al perder el foco, así que el clic en la fila volvía a buscar lo mismo y reemplazaba la tabla.
- **El arreglo:** el evento `change` sigue filtrando con los desplegables y las opciones, pero ya no con el campo de texto (`change[target.id != 'f-buscar']`). El filtrado mientras se escribe pasó de `keyup` a `input` (con la misma espera de 400 ms): así cubre también pegar con el mouse, el autocompletado del navegador y la cruz del campo para borrar, que antes filtraban "de rebote" con ese `change`.

## 2. Qué se cambió

| Archivo | Formulario |
|---|---|
| `inventario/inventario.html` | Los filtros del inventario (y el comentario que explica sus eventos). |
| `clientes/clientes.html` | La búsqueda de clientes. |
| `usuarios/usuarios.html` | La búsqueda y el filtro de usuarios. |
| `descuentos/descuentos.html` | Los filtros de descuentos. |
| `ventas/ventas.html` | Los filtros de la pestaña de ventas y los de la de reservas (`f-buscar-reserva`). |

La pantalla de roles no tenía el problema (no usa `change`).

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Pruebas de las cinco pantallas, en una copia | 765 pasan. |
| `pytest` completo, en el proyecto | **2715 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| Verificación manual | A cargo del autor: en cada pantalla, buscar por texto y hacer clic en una fila (se despliega al primer clic); cambiar un desplegable (filtra); pegar con el mouse, elegir una búsqueda anterior y borrar con la cruz (filtran). |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_filtros`.
