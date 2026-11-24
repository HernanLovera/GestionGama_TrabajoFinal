# IMPL-219: el botón del precio en masa no cambia la dirección

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Inventario |
| **Tipo de cambio** | Defecto que encontró el autor al probar el sistema: decisión, caso, prueba, fase roja, corrección (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (24/11/2026): la decisión, el caso, la prueba y la fase roja (respuesta 1223); el código (1224). |
| **Decisiones** | D-1295 ([PRUEBAS_inventario_precio_en_masa.md](../pruebas/PRUEBAS_inventario_precio_en_masa.md)) |
| **Pruebas** | CP-2262 |

---

## 1. Qué se resolvió

- **Después de confirmar la modificación en masa, la pantalla quedaba en blanco y sin formato.**
  - El botón &quot;Modificar precio en masa&quot; está dentro del formulario de los filtros. Ese formulario lleva los filtros a la dirección (`hx-push-url="true"`), y el botón lo heredaba.
  - Al abrir la ventana, la dirección del navegador pasaba a `/inventario/precio-en-masa/`. La recarga después de confirmar (`HX-Refresh`) abría esa dirección: la ventana sola, sin la pantalla de inventario ni sus estilos.
  - Ahora el botón tiene `hx-push-url="false"`, como los botones de alta de descuentos (D-859), pedidos y proveedores.
- **El botón a la izquierda** (segundo problema que informó el autor) no era un defecto. El navegador tenía guardada la hoja de estilos anterior, sin la regla que lo alinea a la derecha. Con Ctrl+F5 se ve bien (lo confirmó el autor).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/inventario/templates/inventario/inventario.html` | El botón tiene `hx-push-url="false"`, con un comentario que explica por qué. |
| `apps/inventario/tests/test_vistas_precio_en_masa.py` | CP-2262: dentro del formulario de los filtros, todo elemento que hace un pedido tiene `hx-push-url="false"`. |
| `docs/Inventario/pruebas/PRUEBAS_inventario_precio_en_masa.md` | D-1295 y CP-2262. |

## 3. Registros

- [Pruebas_FRoja_Inventario_50.md](../pruebas/Pruebas_FRoja_Inventario_50.md): 1 falla y 969 pasan.
- [Pruebas_FVerde_Inventario_52.md](../pruebas/Pruebas_FVerde_Inventario_52.md): 970 pasan.
- [Pruebas_Mutacion_Inventario_34.md](../pruebas/Pruebas_Mutacion_Inventario_34.md): 1 de 1 detectado.

## 4. Pendiente

- **En el servidor:** subirlo junto con IMPL-218, en el despliegue de notificaciones (paso 9).
