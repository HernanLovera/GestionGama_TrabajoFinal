# IMPL-218: modificar el precio de compra en masa

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Inventario (el caso de uso nuevo), Roles (el permiso), Auditoría y Notificaciones (la operación nueva en sus listas) |
| **Tipo de cambio** | Funcionalidad agregada a pedido del autor: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (24/11/2026): las respuestas 1192 a 1205 (el diseño); los documentos (1206); las pruebas y sus nombres (1207, 1208); la copia al proyecto y la fase roja (1209); las subcategorías sin &quot;Todas&quot; (1210); el código y sus nombres, y las correcciones de dos pruebas (1211); la migración (1212); los sobrevivientes de la mutación (1213 a 1221); los agregados a los casos y a las pruebas, y el cambio de `fraccionados()` (1222). |
| **Decisiones** | D-1283 a D-1294 ([PRUEBAS_inventario_precio_en_masa.md](../pruebas/PRUEBAS_inventario_precio_en_masa.md)); el permiso 41 en `docs/Roles/pruebas/PRUEBAS_roles_modelos.md` (D-1284) |
| **Pruebas** | CP-2248 a CP-2261; CP-1032, CP-1033, CP-1061 y CP-1067 (roles); la cobertura de los logs (auditoría) y la tabla de destinatarios (notificaciones) |

---

## 1. Qué se agregó

- **El botón &quot;Modificar precio en masa&quot;**, debajo de los filtros de la pantalla de inventario. Solo lo ve quien tiene el permiso nuevo `inventario.modificar_precio_en_masa`. El permiso es solo del Gerente: la migración se lo da, y el rol de ejemplo Repositor no lo tiene.
- **La ventana:**
  - aumentar o disminuir;
  - un porcentaje entero desde 1, con un máximo de 99 al disminuir;
  - los filtros de categoría, subcategorías, marca, modelo y tamaño, con &quot;---&quot; y &quot;Todas&quot;/&quot;Todos&quot;. Las subcategorías no tienen &quot;Todas&quot;.
- **Qué productos alcanza:** los paquetes activos con precio de compra mayor que 0 que cumplen los filtros. La categoría elegida incluye sus subcategorías de dos niveles. Si ningún producto cumple, se avisa en la ventana.
- **La confirmación** dice cuántos productos y cuántos fraccionados alcanza el cambio, y pide la contraseña. &quot;Cancelar&quot; vuelve a la ventana con lo cargado.
- **El cambio:**
  - todo o nada, con los productos bloqueados en orden;
  - el precio de compra se redondea al centavo y la mitad sube;
  - el modelo recalcula los precios de venta y de los fraccionados, y registra el historial;
  - si algún precio superara el máximo, nada cambia y el error nombra el producto.
- **El log** (&quot;Modificación de precio en masa&quot;) guarda los productos y los fraccionados que cambiaron, con el ajuste y el porcentaje.
- **La notificación** llega a todos. Dice, por ejemplo, &quot;disminución del 15 % en el precio de compra de 2 productos&quot;. El mensaje de éxito y la notificación cuentan los productos alcanzados (D-1294).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/inventario/forms.py` | `PrecioEnMasaForm`: el ajuste, el porcentaje, los filtros en cascada y sus controles; `productos()`, `fraccionados()` y `factor()`. |
| `apps/inventario/models.py` | `ProductoEmpaquetado.modificar_precio_en_masa`. |
| `apps/inventario/auditoria.py` | `fotos_del_precio_en_masa` y `despues_del_precio_en_masa`. |
| `apps/inventario/views/precio_en_masa.py` (nuevo) | Las vistas `mostrar_`, `confirmar_`, `volver_` y `aplicar_precio_en_masa`, y sus funciones de ayuda. |
| `apps/inventario/views/__init__.py`, `urls.py` | Las vistas y sus direcciones, en `precio-en-masa/`. |
| `templates/inventario/partials/_modal_precio_en_masa.html` (nueva), `inventario.html`, `static/css/inventario.css` | La ventana y el botón. |
| `apps/auditoria/servicios.py`, `apps/notificaciones/destinatarios.py` | La operación nueva en la lista de auditoría y en la tabla de destinatarios (a todos). |
| `apps/roles/migrations/0010_permiso_de_precio_en_masa.py` (nueva), `poblar_roles.py` | El permiso para el Gerente; el Repositor no lo tiene. |
| Pruebas | `test_vistas_precio_en_masa.py` (nueva); los 41 permisos en las pruebas de roles; la cobertura de auditoría y de notificaciones. |

## 3. Registros

- [Pruebas_FRoja_Inventario_49.md](../pruebas/Pruebas_FRoja_Inventario_49.md): 34 fallan y 1218 pasan.
- [Pruebas_FVerde_Inventario_51.md](../pruebas/Pruebas_FVerde_Inventario_51.md): 1252 pasan.
- [Pruebas_Mutacion_Inventario_33.md](../pruebas/Pruebas_Mutacion_Inventario_33.md): 35 de 39 detectados. Los 4 que sobreviven los decidió el autor: uno equivalente y tres aceptados sin prueba. Después de los agregados pasan 1253.

## 4. Pendiente

- **En el servidor:** subir estos cambios con el despliegue de notificaciones (paso 9), incluida la migración `roles/0010`.
