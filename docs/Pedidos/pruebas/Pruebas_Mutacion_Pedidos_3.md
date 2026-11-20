# Pruebas — Mutación 3 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Paso 3, crear un pedido a mano (D-1008 a D-1015): `Pedido.realizar`, `ItemCatalogoPrecios.datos_para_pedido`, los formularios, las vistas y las ventanas |
| **Pruebas** | Para cada mutante: `apps/pedidos/tests/test_vistas_crear_pedido.py` y, de `apps/pedidos/tests/test_models.py`, `TestRealizar` y `TestLasFilasParaPedir` |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_2.md](Pruebas_Mutacion_Pedidos_2.md) |
| **Implementación** | [IMPL-175](../implementaciones/IMPL-175_crear_pedido.md) |
| **Método** | 52 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**48 de 52 detectados.** La primera corrida dejó 11 sobrevivientes; con las respuestas del autor 585 a 592 se agregaron CP-1892 y pasos a CP-1877, CP-1881, CP-1882, CP-1888 y CP-1890, y se volvieron a correr los 11: quedan 4, explicados abajo.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| M01 | realizar no controla el proveedor dado de baja | `pedidos/models.py` | Detectado (CP-1873) |
| M02 | realizar acepta un pedido sin productos | `pedidos/models.py` | Detectado (CP-1873) |
| M03 | realizar no controla que la fila se pueda pedir | `pedidos/models.py` | Detectado (CP-1873) |
| M04 | realizar no compara el precio mostrado | `pedidos/models.py` | Detectado (CP-1873) |
| M05 | realizar acepta filas de otro proveedor | `pedidos/models.py` | Detectado (CP-1873) |
| M06 | el precio total no se multiplica por la cantidad | `pedidos/models.py` | Detectado (CP-1871, CP-1891) |
| M07 | el código no sigue al más alto | `pedidos/models.py` | Detectado (CP-1872) |
| M08 | si el correo falla, el pedido queda igual | `pedidos/models.py` | Sobrevive; aceptado por el autor (585). El sistema no ignora la falla del correo y CP-1874 lo verifica; el correo simulado de las pruebas lanza el error aunque se le pida ignorarlo, así que no detectaría que alguien agregue `fail_silently=True`. El autor decidió no cambiar el correo simulado. |
| M09 | otro asunto del correo | `pedidos/models.py` | Detectado (CP-1871, CP-1891) |
| M10 | el total sin separador de miles | `pedidos/models.py` | Detectado (CP-1871) |
| M11 | la línea sin el código del proveedor | `pedidos/models.py` | Detectado (CP-1871) |
| M12 | el correo a otra dirección | `pedidos/models.py` | Detectado (CP-1871, CP-1874, CP-1887, CP-1889, CP-1891) |
| P01 | se piden filas de proveedores dados de baja | `proveedores/models.py` | Detectado (CP-1892), con los casos agregados después de la primera corrida |
| P02 | se piden filas con precio 0 | `proveedores/models.py` | Detectado (CP-1873, CP-1881, CP-1882) |
| P03 | se piden filas de productos dados de baja | `proveedores/models.py` | Detectado (CP-1873, CP-1882) |
| F01 | se ofrecen proveedores sin filas para pedir | `forms.py` | Detectado (CP-1877, CP-1878, CP-1879) |
| F02 | los proveedores no van por nombre | `forms.py` | Detectado (CP-1877), con los casos agregados después de la primera corrida |
| F03 | otro mensaje sin proveedor | `forms.py` | Detectado (CP-1879) |
| F04 | la tabla acepta filas de otro proveedor | `forms.py` | Detectado (CP-1890), con los casos agregados después de la primera corrida |
| F05 | no se compara el precio mostrado | `forms.py` | Sobrevive; aceptado (586). El precio mostrado se compara en el formulario y otra vez en `Pedido.realizar`, con las filas bloqueadas: sin la del formulario, el modelo rechaza igual y el usuario ve lo mismo. Se deja en las dos capas, como el resto del proyecto (lo que depende de la base, en el formulario; el modelo lo vuelve a controlar al guardar). |
| F06 | una fila repetida se cuenta dos veces | `forms.py` | Detectado (CP-1890), con los casos agregados después de la primera corrida |
| F07 | las cantidades no se controlan | `forms.py` | Detectado (CP-1883) |
| F08 | se acepta la tabla vacía | `forms.py` | Detectado (CP-1883) |
| F09 | el catálogo cambió y no se avisa | `forms.py` | Detectado (CP-1888, CP-1890) |
| F10 | los precios ocultos como número | `forms.py` | Detectado (CP-1884, CP-1891) |
| F11 | agregar acepta una fila de otro proveedor | `forms.py` | Detectado (CP-1882) |
| F12 | agregar acepta una fila repetida | `forms.py` | Detectado (CP-1882) |
| F13 | agregar pone la cantidad vacía | `forms.py` | Detectado (CP-1882, CP-1891) |
| F14 | agregar controla las cantidades | `forms.py` | Detectado (CP-1882), con los casos agregados después de la primera corrida |
| V01 | la ventana del proveedor sin el permiso | `views/crear.py` | Detectado (CP-1875) |
| V02 | confirmar el pedido sin el permiso | `views/crear.py` | Detectado (CP-1875) |
| V03 | el buscador busca en todos los catálogos | `views/crear.py` | Detectado (CP-1881, CP-1891) |
| V04 | más de 10 sugerencias | `views/crear.py` | Detectado (CP-1881), con los casos agregados después de la primera corrida |
| V05 | las sugerencias sin orden por nombre | `views/crear.py` | Sobrevive; equivalente. Los productos ya se ordenan por nombre por defecto (`ordering = ["nombre"]` del modelo): sin el `order_by` el resultado es el mismo. |
| V06 | el anuncio sin el proveedor ni los productos | `views/crear.py` | Detectado (CP-1887) |
| V07 | la falla del correo se anuncia como éxito | `views/crear.py` | Detectado (CP-1889) |
| V08 | el mensaje de éxito sin el código | `views/crear.py` | Detectado (CP-1887, CP-1891) |
| V09 | otro mensaje si falla el correo | `views/crear.py` | Detectado (CP-1889) |
| V10 | la confirmación no lleva los precios mostrados | `views/crear.py` | Detectado (CP-1884, CP-1891) |
| V11 | la pregunta de cancelar lleva los precios | `views/crear.py` | Detectado (CP-1886) |
| V12 | si realizar rechaza, no se informa por qué | `views/crear.py` | Detectado (CP-1888), con los casos agregados después de la primera corrida |
| V13 | el aviso de agregar no va a la ventana | `views/crear.py` | Sobrevive; aceptado por el autor (592): no se agrega el caso de agregar un producto con el proveedor ya dado de baja. |
| V14 | el subtotal no se multiplica por la cantidad | `views/crear.py` | Detectado (CP-1884, CP-1891) |
| T01 | Crear pedido cambia la dirección | `pedidos.html` | Detectado (CP-1876) |
| T02 | la X de los productos cierra sin preguntar | `_modal_productos_pedido.html` | Detectado (CP-1886) |
| T03 | otro rótulo del precio | `_lista_productos_pedido.html` | Detectado (CP-1880) |
| T04 | el contador siempre en plural | `_lista_productos_pedido.html` | Detectado (CP-1882) |
| T05 | la sugerencia agrega por el producto y no por la fila | `_sugerencias_pedido.html` | Detectado (CP-1881, CP-1891) |
| T06 | la confirmación sin el total | `_modal_confirmar_pedido.html` | Detectado (CP-1884, CP-1891) |
| T07 | Aceptar de la pregunta no cierra | `_modal_cancelar_pedido.html` | Detectado (CP-1886) |
| T08 | el desplegable sin la opción vacía | `_modal_proveedor_pedido.html` | Detectado (CP-1877) |
| T09 | la columna de la marca muestra la categoría | `_lista_productos_pedido.html` | Detectado (CP-1882, CP-1883, CP-1885, CP-1886, CP-1888, CP-1891) |
