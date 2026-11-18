# IMPL-047: baja de productos (paso 8)

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); descuentos (punto de contacto nuevo); usuarios (permisos) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (18/10/2026): decisiones, pruebas, fase roja, implementación y elementos nuevos |
| **Decisiones** | D-44, D-48 a D-51, D-79, D-86 y D-139 a D-146 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-269 a CP-281 (24 casos que se ejecutan y 1 de integración, omitido) |
| **Documentación** | CU-03, CU-06, CO-05, CO-06, DSS de CU-03, DSD de CO-05 y CO-06, RF-01, RF-20, RF-21, RNF-10 |

---

## 1. Qué se resolvió

El paso 8 del orden acordado: la baja de un producto empaquetado (y, con él, de su fraccionado) desde la pantalla del inventario (CU-03 y CU-06). La operación del modelo (`dar_baja()`, que controla los pendientes, da de baja el paquete y su fraccionado y avisa a descuentos) ya estaba implementada y probada.

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-139 | Flujo como en las clasificaciones: pedir la baja consulta los pendientes (DSD de CO-05) y muestra lo que la impide o la confirmación (stock restante, descuentos que dejan de aplicarse, fraccionado); "Confirmar" da de baja con `dar_baja()`, que vuelve a controlar los pendientes; "Cancelar" cierra el modal. |
| D-140 | Permiso `inventario.baja_producto`, para el gerente y el empleado. |
| D-141 | Punto de contacto nuevo DEP-10 `descuentos_del_producto(producto)` (descuentos), con `NotImplementedError` hasta implementar el módulo; simulado en las pruebas. Mientras pedidos, proveedores, reservas y descuentos no estén implementados, la baja no funciona en el sistema real. |
| D-142 | Inexistente o ya dado de baja: "El producto no existe". Fraccionado: "No se puede dar de baja un producto fraccionado sin su empaquetado de origen" (medida de seguridad: la pantalla no ofrece ese botón). |
| D-143 | Lo que impide la baja, con los textos del modelo. |
| D-144 | Si aparece un pendiente al confirmar, se informa en el modal, sin dar de baja ni anunciar. |
| D-145 | Después de la baja, la pantalla se recarga con Producto "X" dado de baja con éxito (o Productos "X" y "Y" dados de baja con éxito), o que no se pudo. |
| D-146 | Una notificación, "Baja de producto", con un detalle que nombra los productos, igual en el éxito y en la falla (el resultado lo indica el anuncio). |

Otras decisiones del autor en la implementación: aprobar la función `validar_operacion_baja`, la plantilla nueva `_modal_aviso.html` y quitar las funciones que ya no se usaban; el texto "Stock restante: N paquetes" de la confirmación, con el singular sin un caso de prueba propio.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 13 CP: 24 casos y uno de integración omitido (D-52). Aprobados por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (secciones 18 y 19) |
| Fase roja | En una copia, con las dos vistas anteriores vaciadas, el botón quitado y DEP-10 agregado vacío: **22 de 24 fallan por su regla**; 2 verifican que algo no ocurra. Contra la implementación anterior pasaban 4. | [Pruebas_FRoja_Inventario_34.md](../pruebas/Pruebas_FRoja_Inventario_34.md) |
| Implementación | Verificada primero en una copia, presentada al autor y aprobada. | — |
| Fase verde | **696 pasan, 0 fallan, 15 omitidas.** No hizo falta corregir ninguna prueba. | [Pruebas_FVerde_Inventario_35.md](../pruebas/Pruebas_FVerde_Inventario_35.md) |
| Mutación | 34 mutaciones, 33 detectadas; **los 24 casos fallan con una mutación de su propia regla**. La no detectada (M24, el singular del stock) queda sin prueba por decisión del autor. | [Pruebas_Mutacion_Inventario_17.md](../pruebas/Pruebas_Mutacion_Inventario_17.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/productos.py` | `validar_operacion_baja()` (nueva: permiso, producto existente y activo, empaquetado) y las vistas `eliminar_producto` (consulta pedidos, consultas y reservas; muestra el impedimento o la confirmación con el stock, los descuentos y el fraccionado) y `aplicar_eliminar` (da de baja con `dar_baja()` dentro de `ejecutar_operacion`; si el modelo encuentra un pendiente, lo informa; recarga la pantalla). Se quitaron `obtener_instancia_y_config` y los imports que ya no se usaban. |
| `apps/inventario/views/comunes.py` | Se quitó `redirigir_al_inventario`, que ya no usa ninguna vista. |
| `_modal_aviso.html` (nueva) | Modal con un aviso y "Cerrar". |
| `_tabla_productos.html` | El botón de baja, solo con el permiso. |
| `apps/descuentos/servicios.py` | DEP-10 `descuentos_del_producto(producto)`, con `NotImplementedError`. |
| `apps/usuarios/servicios.py` | Permiso provisorio `inventario.baja_producto` (gerente y empleado). |
| Pruebas | `test_vistas_baja_producto.py` (CP-269, CP-271 a CP-281) y CP-270 en `apps/usuarios/tests/test_servicios.py`. |

## 5. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 35: 269 aprobados y 12 pendientes (las integraciones con módulos todavía no implementados o adaptados).

## 6. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **696 pasan, 0 fallan, 15 omitidas** (fase verde 35). |
| `ruff check` (archivos de Python modificados) | Sin observaciones. |

## 7. Próximo paso

Paso 9: el admin de inventario.
