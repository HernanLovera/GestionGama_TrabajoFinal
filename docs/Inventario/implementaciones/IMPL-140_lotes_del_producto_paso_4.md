# IMPL-140: Los lotes del producto, paso 4

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Inventario y descuentos |
| **Tipo de cambio** | Cambio de diseño pedido por el autor (TF del 13/11/2026: CU-90 paso 5 y CU-91 precondición), con TDD |
| **Aprobado por** | Autor del proyecto: el orden del alta (primero los lotes, después el descuento), que el alta automática del descuento ya no pida los lotes, el alta manual sin cambios (solo si hay unidades sin cargar), sin el permiso de cargar lotes directo al descuento, el aviso si falla el pedido de la carga, los mensajes juntos al final, la corrección del comentario de fraccionar; D-740 a D-743 y los casos (CP-481 unido a CP-435); las ayudas nuevas de las pruebas (`cargar_los_lotes`, `lleva_a_la_carga`, `inventario`, `CARGA_DE_LOTES`, `URL_CARGA_DE_LOTES`) y la limpieza de las que quedaron sin uso; quitar el parámetro `descuento` de `terminar_alta_expiracion` |
| **Plan** | [PLAN_lotes_del_producto.md](../pruebas/PLAN_lotes_del_producto.md), paso 4 (el último) |
| **Decisiones** | D-740 a D-742 (pantallas de inventario), D-743 (pantallas de descuentos) |
| **Registros** | [Fase roja 47](../pruebas/Pruebas_FRoja_Inventario_47.md), [fase verde 49](../pruebas/Pruebas_FVerde_Inventario_49.md), [mutación 31](../pruebas/Pruebas_Mutacion_Inventario_31.md) |

---

## 1. Qué se resolvió

- **Alta de un expirable con stock:** registrado el producto, primero se abre la carga obligatoria de sus lotes y, al confirmarla, la ventana de su descuento por expiración; después, la del fraccionado si corresponde, y al final se recarga el inventario con todos los mensajes juntos. Antes los lotes se pedían recién al crear el descuento, así que si el usuario lo cancelaba quedaban sin cargar.
- **Sin stock o sin el permiso de cargar lotes:** se va directo al descuento. Sin el permiso, el producto queda con el aviso de unidades por cargar en inventario.
- **Sin ventana del descuento** (el usuario no puede crearlo): los lotes y después la recarga.
- **Si falla el pedido de la carga:** el producto queda registrado, se avisa &quot;No se pudo solicitar la carga de lotes de "X". Puede cargarlos desde la pantalla de inventario.&quot; y se sigue con el descuento.
- **Alta automática del descuento:** creado el descuento, ya no se piden los lotes (ya están cargados).
- **Alta manual del descuento:** sin cambios: se abre la carga solo si el producto tiene unidades sin cargar.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/productos.py` | `aplicar_agregar`: pide el descuento y después la carga de los lotes, con la ventana del descuento como lo que sigue; avisa si falla cualquiera de los dos pedidos. Se corrige el comentario de `aplicar_fraccionar` (la propuesta ya no depende del descuento). |
| `apps/descuentos/views/expiracion.py` | `terminar_alta_expiracion` ya no pide la carga de los lotes y deja de recibir el descuento; `aplicar_alta_automatica_expiracion` deja de guardarlo. |
| `apps/inventario/tests/test_vistas_alta_producto.py` | La sección 11.1 reescrita: CP-100 a CP-102, CP-111 y CP-1333 a CP-1336. |
| `apps/descuentos/tests/test_vistas_alta_expiracion.py` | CP-427, CP-429, CP-431 y CP-432 sin la carga de lotes; CP-435 reescrito con el antiguo CP-481 como variante; se quitan las ayudas que quedaron sin uso. |
| Documentos | D-740 a D-743, los casos, la fila de CU-01 en los cambios al TF y el plan. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2755 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. Este paso no tiene migración. |
| Mutación | 10 de 10 (ver la mutación 31). |
| Verificación manual | A cargo del autor: dar de alta un producto expirable con stock abre la carga de lotes, que no se puede cerrar; al confirmarla aparece la ventana del descuento y, si es fraccionable, después la del fraccionado; al final, los mensajes juntos. Sin stock, va directo al descuento. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_lotes_paso4` (documentos) y `scratchpad/respaldo_lotes_paso4/codigo` (código).
- **Al escribir los documentos,** un script se cortó a mitad y alcanzó a escribir el documento de pantallas de inventario; se restauró desde el respaldo y se verificó que quedara idéntico antes de volver a aplicar los cambios.
- **Con este paso termina el plan de los lotes del producto.** Queda en `Cambios_pendiente_documentacion2.md` (sección 1.2) lo que hay que cambiar en el TF y el modelo relacional.
