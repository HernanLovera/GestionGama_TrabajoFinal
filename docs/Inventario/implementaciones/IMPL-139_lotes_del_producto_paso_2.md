# IMPL-139: Los lotes del producto, paso 2

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Inventario, descuentos y roles |
| **Tipo de cambio** | Cambio de diseño pedido por el autor (TF del 13/11/2026: CU-91 y CU-97), con TDD |
| **Aprobado por** | Autor del proyecto: unir los pasos 2, 3 y 5 del plan; D-729 a D-739; los casos (los 30 que pasan de descuentos, CP-1326 a CP-1332, CP-454 y CP-492); el botón &quot;Ver lotes&quot; con el triángulo; `producto_para_lotes`; las funciones `pasar_a_inventario` y `volver_a_descuentos` de la migración; la clave de sesión escrita en la vista y en el servicio; el control de `leer_lista`; el cálculo de las unidades por cargar en la pantalla; los cierres de la mutación (CP-466 pasos 4 y 5, CP-1329, CP-1332 paso 2, C01 sin prueba); el respaldo y la migración de la base real |
| **Plan** | [PLAN_lotes_del_producto.md](../pruebas/PLAN_lotes_del_producto.md), pasos 2, 3 y 5 |
| **Decisiones** | D-729 a D-738 (pantallas de inventario), D-739 (pantallas de descuentos) |
| **Registros** | [Fase roja 46](../pruebas/Pruebas_FRoja_Inventario_46.md), [fase verde 48](../pruebas/Pruebas_FVerde_Inventario_48.md), [mutación 30](../pruebas/Pruebas_Mutacion_Inventario_30.md) |

---

## 1. Qué se resolvió

- **La ventana de los lotes es de inventario**, por producto: ver, modificar, la carga automática y la propuesta del fraccionado. Se titula &quot;Lotes de {producto}&quot;. &quot;P. con descuento&quot; aparece solo si el producto tiene un descuento por expiración no dado de baja.
- **Ver los lotes** pide el permiso de ver el inventario o el de ver los descuentos (el botón está en las dos pantallas). **Modificarlos** pide `inventario.cargar_lotes`.
- **El pedido de la carga** (`solicitar_carga_de_lotes`) pasa a inventario y ya no depende del descuento. Lo usan fraccionar y el alta del descuento por expiración, que le pasa lo que sigue después de la carga (antes lo anotaba aparte).
- **La pantalla de inventario** tiene &quot;Ver lotes&quot; a la derecha de la parte desplegable de cada producto expirable. Si faltan unidades por cargar, a su izquierda aparece el triángulo rojo con &quot;Faltan cargar N unidades&quot;.
- **&quot;Ver (N)&quot; de descuentos** abre la ventana de inventario del producto del descuento.
- **El permiso** `descuentos.cargar_lotes` se renombra a `inventario.cargar_lotes` (el mismo permiso, con la descripción nueva): los roles que lo tenían lo conservan. En la base real: Gerente, Empleado y el rol 4.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/servicios.py` (nuevo) | `solicitar_carga_de_lotes(request, producto, propuesta=None, al_terminar=None)`. |
| `apps/inventario/views/lotes.py` (nuevo, desde descuentos) | Las vistas de la ventana, por producto; `producto_para_lotes` controla el permiso y el producto. |
| `apps/inventario/forms.py` | Recibe `unidades_por_cargar`, `QuitarLoteForm`, `CargaDeLotesForm` y `LoteForm` de descuentos. |
| `apps/inventario/urls.py` y `views/__init__.py` | Las 8 direcciones `productos/<pk>/lotes/...`. |
| `apps/inventario/templates/inventario/partials/_modal_ver_lotes.html`, `_modal_modificar_lotes.html` y `_modal_propuesta_lotes.html` (desde descuentos) | Los títulos con el producto; las direcciones de inventario. |
| `apps/inventario/views/inventario.py` y `_tabla_productos.html` | Las unidades por cargar de los expirables de la página; el botón &quot;Ver lotes&quot; y el triángulo. |
| `apps/inventario/views/productos.py` | Usa el pedido de inventario; el aviso de fraccionar dice &quot;pantalla de inventario&quot;. |
| `apps/descuentos/views/expiracion.py` | Usa el pedido de inventario y le pasa lo que sigue; se quita `anotar_al_terminar`. |
| `apps/descuentos/servicios.py`, `forms.py`, `urls.py`, `views/__init__.py` | Sin el pedido, los formularios, las direcciones y la vista de los lotes. Se borran `views/lotes.py` y las tres plantillas de la ventana. |
| `_tabla_expiracion.html` | &quot;Ver (N)&quot; abre la ventana de inventario. |
| `static/css/modales.css` y `descuentos.css` | `.celda-lotes` y `.aviso-lotes` pasan a `modales.css`; nueva `.detalle-cuerpo .celda-lotes { margin-left: auto; }`. |
| `apps/roles/migrations/0003_permiso_de_cargar_lotes.py` (nuevo) | Renombra el permiso (y lo devuelve al deshacerla). **Aplicada a la base real.** |
| Pruebas | `test_vistas_lotes.py` y `test_servicios.py` de inventario (nuevos); se borra `test_vistas_lotes.py` de descuentos; las de fraccionar, alta del descuento por expiración, CSRF, CP-454 y roles, con las direcciones y el permiso nuevos. |
| Documentos | D-729 a D-739, los casos, DEP-07b (pasa a inventario) en las dependencias de inventario y el plan. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2752 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Mutación | 37 de 38 (C01, la posición del botón, sin prueba; ver la mutación 30). |
| Verificación manual | A cargo del autor: en inventario, &quot;Ver lotes&quot; aparece a la derecha solo en los expirables, con el triángulo si faltan unidades; abre la ventana y &quot;Modificar lotes&quot; funciona; en descuentos, &quot;Ver (N)&quot; abre la misma ventana; fraccionar un expirable abre la propuesta; el alta de un descuento por expiración con stock sin cargar abre la carga y después sigue. |

## 4. Para tener en cuenta

- **Respaldo de la base antes de migrar:** `respaldos/gamagestion_antes_lotes_paso2_20261113.dump`.
- **Respaldo de los archivos originales:** `scratchpad/respaldo_lotes_paso2` (documentos), `scratchpad/respaldo_lotes2_codigo` (código) y `scratchpad/respaldo_lotes2_huecos` (los cierres de la mutación).
- **Las copias de mutación** estaban atrasadas en archivos del 12/11 que no son de este paso (filtros, Pedidos, inicio de sesión): se igualaron al proyecto antes de mutar.
- **Paso 4 pendiente:** al dar de alta un producto expirable con stock, todavía se pide primero el descuento; la carga obligatoria de lotes antes del descuento es de ese paso. Fraccionar ya pide la propuesta sin depender del descuento.
