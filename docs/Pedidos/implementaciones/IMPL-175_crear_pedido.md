# IMPL-175: crear un pedido a mano (paso 3)

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (crear un pedido); proveedores (las filas del catálogo que se pueden pedir) |
| **Tipo de cambio** | Paso 3 del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19 y 20/11/2026): las imágenes de las ventanas y las respuestas 563 a 592, los documentos, las pruebas, la implementación y los casos agregados después de la mutación |
| **Decisiones** | D-1008 a D-1010 ([PRUEBAS_pedidos_modelos.md](../pruebas/PRUEBAS_pedidos_modelos.md)); D-1011 a D-1015 ([PRUEBAS_pedidos_pantallas.md](../pruebas/PRUEBAS_pedidos_pantallas.md)) |
| **Pruebas** | CP-1871 a CP-1874 y CP-1892 (`apps/pedidos/tests/test_models.py`); CP-1875 a CP-1891 (`apps/pedidos/tests/test_vistas_crear_pedido.py`); CP-1891 es el recorrido completo de CU-101 |
| **Documentación** | CU-101, CO-113 a CO-116, RF-20, RF-22, RF-23 |

---

## 1. Qué se resolvió

- **&quot;Crear pedido&quot;** abre la ventana para elegir el proveedor, sin cambiar la dirección: solo los activos con al menos una fila del catálogo que se puede pedir, por nombre.
- **&quot;Agregar productos&quot;**: el buscador sugiere hasta 10 filas del catálogo de ese proveedor, por el nombre o el código del producto; la tabla muestra Nombre, Código prod., Marca, Modelo, Tamaño, Precio C. y Cantidad a pedir, con el contador de los seleccionados. Al agregar no se controlan las cantidades; al aceptar, sí, cada una en su fila.
- **La confirmación** muestra cada producto con su precio y el total; &quot;Cancelar&quot; vuelve con todo lo cargado. &quot;Cancelar&quot; y la X de los productos preguntan antes de perder lo cargado.
- **El registro** (`Pedido.realizar`): en una transacción, con el proveedor, las filas y sus productos bloqueados y releídos; el precio sale del catálogo (el mostrado solo se compara); el correo al proveedor sale antes de terminar: si falla, no queda nada. Si el catálogo cambió, vuelve a los productos con el aviso.
- **Las filas que se pueden pedir** (`ItemCatalogoPrecios.datos_para_pedido()`, respuesta 581): de un proveedor activo, vinculadas a un empaquetado activo y con precio mayor a 0.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/proveedores/models.py` | `ItemCatalogoPrecios.datos_para_pedido()`. |
| `apps/pedidos/models.py` | `Pedido.realizar`, con el correo al proveedor. |
| `apps/pedidos/forms.py` | `ProveedorPedidoForm`, `ProductosPedidoForm` (con `filas`, `productos_elegidos()` y `datos_validados()`, como `ConsultaForm`; respuesta 582), `AgregarProductoPedidoForm` y `BusquedaProductoPedidoForm`. |
| `apps/pedidos/views/crear.py`, `views/__init__.py` | Nuevo: las ocho vistas, con `aviso()` y `ventana_de_productos()` (respuesta 583). |
| `apps/pedidos/urls.py` | Las ocho direcciones bajo `nuevo/`. |
| `apps/pedidos/templates/pedidos/pedidos.html` | El botón &quot;Crear pedido&quot; abre la ventana. |
| `apps/pedidos/templates/pedidos/partials/` | Nuevas: `_modal_proveedor_pedido`, `_modal_productos_pedido`, `_lista_productos_pedido`, `_sugerencias_pedido`, `_modal_confirmar_pedido` y `_modal_cancelar_pedido`. |
| `static/css/pedidos.css` | Los estilos de las ventanas. |
| Pruebas | Nuevo: `test_vistas_crear_pedido.py`; `test_models.py` (secciones 7 y la de las filas para pedir) y la fixture `catalogos` del `conftest.py`. |
| Documentos | D-1008 a D-1015, CP-1871 a CP-1892, el recorrido CP-1891 en `Casos_recorrido_por_CU.md` y los cambios al TF en `Cambios_pendientes_documentacion3.md`. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_3.md](../pruebas/Pruebas_FRoja_Pedidos_3.md): 75 fallan y 69 pasan.
- [Pruebas_FVerde_Pedidos_3.md](../pruebas/Pruebas_FVerde_Pedidos_3.md): la suite completa, 3689 pasan, ninguna falla, 4 omitidas.
- [Pruebas_Mutacion_Pedidos_3.md](../pruebas/Pruebas_Mutacion_Pedidos_3.md): 48 de 52 detectados; 4 sobrevivientes explicados (M08 y V13, aceptados por el autor; F05, el control duplicado a propósito; V05, equivalente).

## 4. Problemas y cambios durante el trabajo

- **CP-1877** decía que López iba antes que Pérez; por nombre es al revés. Se corrigió el documento (aprobado por el autor).
- **CP-1873** tenía un parámetro con el mismo nombre que la fixture de los productos: 8 errores en la primera fase roja; se le cambió el nombre.
- **CP-1881 paso 3:** &quot;pin&quot; también está en &quot;car**pin**tero&quot;: el sistema sugiere bien el martillo y se corrigió lo esperado.
- **CP-1887, CP-1889 y CP-1891:** con el reloj fijado en el futuro, la sesión vencía por inactividad; se inicia dentro del reloj fijado.
- **Los precios ocultos** salían con coma decimal (la plantilla formatea los números): viajan como texto.
- **Mutación:** 11 sobrevivientes en la primera corrida; con las respuestas 585 a 592, CP-1892 nuevo y pasos en CP-1877, CP-1881, CP-1882, CP-1888 y CP-1890. La propuesta de quitar la comparación del precio del formulario se retiró: iba contra el patrón de capas (586).

## 5. En el servidor

`collectstatic`, por `pedidos.css`. Sin migración. Los correos a los proveedores salen con la configuración de correo de siempre.

## 6. Pendiente

- Probar las ventanas en el navegador: el buscador, quitar un producto (y el contador), la pregunta de cancelar y el correo real a un proveedor.
- El paso 4 del plan.
