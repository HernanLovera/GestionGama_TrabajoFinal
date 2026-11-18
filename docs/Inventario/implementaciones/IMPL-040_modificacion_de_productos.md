# IMPL-040: modificación de productos empaquetados y fraccionados (paso 4)

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); usuarios (punto de contacto) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/10/2026): decisiones, pruebas, fase roja, implementación, elemento nuevo y correcciones de piezas anteriores |
| **Decisiones** | D-58, D-59, D-61, D-62 y D-110 a D-114 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-198 a CP-216 (48 casos) |
| **Documentación** | CU-02, CU-05, el DSS de CU-05, CO-03, CO-04, CO-07 y CO-08, los DSD de CO-03 y CO-04, RF-01, RF-02, RF-06, RF-20, RF-21, RNF-10 |

---

## 1. Qué se resolvió

El paso 4 del orden acordado: la modificación de un producto desde la pantalla del inventario, tanto del empaquetado (CU-02) como del fraccionado (CU-05). Las reglas de cada dato y la propagación al fraccionado ya estaban en el modelo (`modificar()` de cada tipo), implementadas y probadas.

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-110 | Un solo permiso, `inventario.modificar_producto` (gerente y empleado), para los dos tipos. Sin él, el botón de modificar de cada producto no aparece y los pedidos informan que no tiene acceso. |
| D-111 | Mismo flujo que el alta: "Guardar" valida y pregunta si está seguro de modificar el producto (con el nombre que tenía); "Cancelar" vuelve al formulario con los cambios (URL nueva `volver_edicion_producto`); "Confirmar" guarda. |
| D-112 | Después de confirmar, la pantalla se recarga y el mensaje aparece arriba de la lista, con el nombre nuevo, o que no se pudo. Si los datos ya no son válidos, se vuelve al formulario con el error. Si el producto no existe o está dado de baja, se informa que no existe. |
| D-113 | El formulario trae solo los datos modificables, completos con su información actual. Nombre de hasta 89 caracteres en el empaquetado y hasta 100 en el fraccionado. El formulario valida todas las reglas, incluido el precio de venta máximo (cierra lo pendiente de D-59 para CU-02). |
| D-114 | Una sola notificación, "Modificación de producto", con el nombre del producto que modificó el usuario; lo que hereda el fraccionado no se nombra. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 19 CP, 48 casos, escritos desde la documentación y las decisiones. Aprobados por el autor (con la corrección del largo del nombre del fraccionado: 100 caracteres). | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (sección 12) |
| Fase roja | En una copia, con las tres vistas anteriores vaciadas, el botón quitado y la vista y URL de "Cancelar" agregadas vacías: **46 de 48 fallan por su regla**; 2 verifican que algo no ocurra. Contra la implementación anterior pasaban 5 (fallaba con `FieldError` por el campo `activo`). | [Pruebas_FRoja_Inventario_27.md](../pruebas/Pruebas_FRoja_Inventario_27.md) |
| Implementación | Presentada al autor y aprobada (sección 4). | — |
| Fase verde | **553 pasan, 0 fallan, 12 omitidas.** No hizo falta corregir ninguna prueba. | [Pruebas_FVerde_Inventario_28.md](../pruebas/Pruebas_FVerde_Inventario_28.md) |
| Mutación | 51 mutaciones, **las 51 detectadas**. **Los 48 casos fallan con una mutación de su propia regla.** | [Pruebas_Mutacion_Inventario_10.md](../pruebas/Pruebas_Mutacion_Inventario_10.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/forms.py` | `ProductoEmpaquetadoForm` y `ProductoFraccionadoForm`, rehechos: reciben el producto, muestran sus datos actuales, traen solo los modificables (todos obligatorios) y validan cada regla (largo del nombre, clasificaciones activas, stock entero o con hasta dos decimales según la medición, precio de compra de 0 o más con dos decimales y sin superar el precio de venta máximo, reposición mayor a cero). |
| `apps/inventario/views/productos.py` | `producto_a_modificar()` (nueva, aprobada): controla el permiso y busca el producto, o devuelve el aviso. Las cuatro vistas: formulario, "Guardar" (valida y pide la confirmación), `volver_edicion_producto` (nueva: vuelve con los cambios) y "Confirmar" (guarda con `modificar()` dentro de `ejecutar_operacion`, anuncia una vez y recarga con `HX-Refresh`). |
| `apps/inventario/views/comunes.py` | Correcciones de piezas anteriores que no funcionaban con el modelo actual: `obtener_producto` busca con `baja=False` (antes, `activo`) y devuelve `None` si no existe o está dado de baja; las claves de `TIPOS` son los valores del modelo. |
| `apps/inventario/urls.py` | La URL `volver_edicion_producto`. |
| `apps/usuarios/servicios.py` | El permiso `inventario.modificar_producto` para el gerente y el empleado. |
| `_tabla_productos.html` | El botón de modificar de cada fila, solo con el permiso. |
| `_modal_producto_empaquetado.html`, `_modal_producto_fraccionado.html` | Campos con los nombres del modelo (`cant_stock`), largos del nombre (89 y 100), bloque de aviso ("no tiene acceso" o "no existe") con "Cerrar", el origen del fraccionado con `producto_origen`, paso del stock por peso de 0,01 y comentarios sin referencias a la documentación. |
| Pruebas | `test_vistas_modificar_producto.py` (CP-198, CP-200 a CP-216) y CP-199 en `test_servicios.py`. |

## 5. Observaciones

- Las vistas anteriores del umbral y de la baja también usan `obtener_producto`; ya fallaban por `activo` y se adaptan en los pasos 5 y 8.
- `bloquear_durante_recalculo` se mantiene en estas vistas hasta el paso 6 (fórmula), como en el alta.

## 6. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 28: 207 aprobados y 9 pendientes (integraciones con módulos todavía no implementados).

## 7. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **553 pasan, 0 fallan, 12 omitidas** (fase verde 28). |
| `ruff check` (archivos modificados) | Sin observaciones nuevas (quedan dos renglones largos que ya estaban en las vistas de fraccionar). |

## 8. Próximo paso

Paso 5: modificar el umbral mínimo (CU-26), con el acuerdo del autor.
