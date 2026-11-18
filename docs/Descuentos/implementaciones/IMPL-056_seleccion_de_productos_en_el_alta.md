# IMPL-056: correcciones del alta de descuento por plazo (selección de productos y recarga)

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos (plantillas de las sugerencias del alta y de la pantalla de descuentos) |
| **Tipo de cambio** | Corrección de dos errores encontrados por el autor al usar la pantalla |
| **Aprobado por** | Autor del proyecto (20/10/2026) |
| **Corrige** | [IMPL-055](IMPL-055_alta_de_descuento_por_plazo.md) (paso 4); D-193 |

---

## 1. Primer error: la selección de productos

Al hacer clic en una sugerencia del buscador de productos, el producto no se agregaba a la lista del alta.

Cada sugerencia pedía agregar el producto (`hx-post` a `seleccionar_producto_plazo`) y, con el mismo clic, borraba la lista de sugerencias (`onclick`). El `onclick` se ejecutaba primero y quitaba de la página el botón elegido; HTMX no envía pedidos de elementos que ya no están en la página, así que el pedido nunca salía.

Las pruebas automáticas no detectaron ninguno de los dos errores: envían el pedido de seleccionar directamente al servidor, sin el clic del navegador (las pruebas de pantalla no ejecutan JavaScript ni HTMX).

### Corrección

En `_sugerencias_productos.html`, el `onclick` se reemplazó por `hx-on::after-request`: las sugerencias y el buscador se limpian recién cuando termina el pedido, ya con el producto agregado a la lista.

## 2. Segundo error: la recarga al confirmar el alta

Al confirmar el alta, la página se recargaba mostrando solo el formulario del alta, sin la estructura ni los estilos del sistema, en la dirección `/descuentos/plazo/agregar/`. El descuento quedaba registrado.

El botón "Agregar desc." está dentro del formulario de los filtros de la pantalla de descuentos, que tiene `hx-push-url="true"` (para que la dirección guarde los filtros). En HTMX los elementos de adentro heredan ese atributo, así que abrir el alta cambiaba la dirección del navegador por la del formulario; al confirmar, la recarga pedida por el servidor (`HX-Refresh`) recargaba esa dirección. En el inventario no pasa porque su botón de alta está fuera del formulario de los filtros.

### Corrección

En `descuentos.html`, los dos botones "Agregar desc." (el de la pestaña por plazo y el de la pestaña por expiración, que tiene el mismo problema) llevan `hx-push-url="false"`: abrir el alta ya no cambia la dirección y la recarga vuelve a la pantalla de descuentos con el mensaje.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Pruebas del módulo de descuentos | **231 pasan, 0 fallan** (sin cambios en las pruebas). |
| Revisión manual en la pantalla | El autor verificó el alta en la pantalla (20/10/2026): agregar productos desde las sugerencias, quitar uno de la lista y la recarga al confirmar, que vuelve a la pantalla de descuentos con el descuento registrado. |
