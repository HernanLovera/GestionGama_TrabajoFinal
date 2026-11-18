# IMPL-033: lista del inventario (paso 2): consulta, filtros, búsqueda y permiso de ver el inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); usuarios (punto de contacto) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/10/2026): pruebas, fase roja, implementación, elementos nuevos y correcciones de CP-155, CP-167 y CP-168 |
| **Decisiones** | D-90 a D-100 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-152 a CP-173 (40 casos) |
| **Documentación** | RF-05, RF-03, RF-20, RF-21, CU-15 a CU-22 y sus DSS, CU-08 (postcondición) |

---

## 1. Qué se resolvió

El paso 2 del orden acordado para adaptar las pantallas: la pantalla del inventario, es decir, la lista de productos con sus filtros, la búsqueda y la paginación. La implementación anterior no funcionaba con el modelo actual: filtraba por `activo`, un campo que ya no existe (`FieldError`), y usaba nombres y valores viejos (`codigo`, `producto_padre`, estados y tipos con otros valores).

También se agregó el permiso de ver el inventario: sin él, el botón no aparece en el menú lateral y la pantalla informa que no tiene acceso.

## 2. Decisiones del autor (D-90 a D-100)

| D | Decisión |
|---|---|
| D-90 | Permiso `inventario.ver_inventario` (provisorio: gerente y empleado). Sin él, el botón no aparece en el menú y la pantalla muestra que no tiene acceso, dentro de la estructura normal del sistema. |
| D-91 | Las consultas no se anuncian. |
| D-92 | Solo productos activos, de los dos tipos; en el detalle del empaquetado, la cantidad de reposición. |
| D-93 | 15 productos por página; el total de resultados, al pie. |
| D-94 | Orden por nombre; las pruebas no lo verifican. |
| D-95 | Búsqueda por nombre o por código: los que contienen el texto, sin distinguir mayúsculas, sin botón "Buscar". |
| D-96 | Categoría en cascada (categoría, subcategoría y subcategoría 2): se filtra por la más específica elegida, con todas sus subcategorías; al filtrar, la respuesta trae los desplegables actualizados. |
| D-97 | Los filtros ofrecen solo clasificaciones activas y alcanzan a los fraccionados. |
| D-98 | Parámetros con los valores actuales del modelo; marca, modelo, tamaño y categorías por id. |
| D-99 | Del contexto, las pruebas usan los nombres existentes y los nuevos `subcategorias` y `subcategorias_2`. |
| D-100 | Los permisos no se simulan en estas pruebas: se usan un empleado y un rol "cajero". |

Otras decisiones del autor en la implementación:

- **Elementos nuevos aprobados:**
  - las funciones de la vista `leer_filtros`, `leer_categorias`, `buscar_categoria` y `obtener_subcategorias`; esta última se llamaba `con_subcategorias` en la propuesta, y el autor eligió el nombre; además, sus variables `nietas` pasaron a llamarse `hijas2`;
  - las plantillas `_filtro_categorias.html`, `_respuesta_filtrado.html` y `sin_acceso.html`;
  - el filtro de plantilla `tiene_permiso`.
- **Por qué hacen falta las dos plantillas de la cascada:** la implementación anterior tenía un único desplegable de categoría, cuyas opciones no cambiaban, así que al filtrar alcanzaba con devolver la tabla. Con la cascada, las opciones de las subcategorías dependen de lo elegido, y esos desplegables están fuera de la tabla. Se descartaron dos alternativas:
  - resolver la cascada con JavaScript en el navegador, que la dejaba fuera de las pruebas automáticas;
  - devolver siempre la página completa, que arma la página entera en cada filtrado.
- **Por qué `obtener_subcategorias` es una función y no un filtro en la vista:** el autor prefirió mantenerla como función, por ser más seguro.
- **Contador:** se actualiza al filtrar, con el texto "N productos". Antes no se actualizaba, aunque un comentario decía que sí.
- **Subcategoría que no corresponde:** cuando no es hija de la categoría elegida (por ejemplo, la que el navegador todavía envía después de cambiar la categoría), el servidor la descarta.
- **Helpers de pantalla:** `cant_stock_texto`, `cant_paquete_texto`, `obtener_inst_hija`, `es_fraccionado` y `formatear_decimal` se mantienen por ahora. Se usan en la tabla y en otras pantallas.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 22 CP, 40 casos, escritos solo a partir de la documentación y de las decisiones. Aprobados por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En una copia, con la vista `inventario` vaciada: 37 casos fallan por su regla, y los 3 restantes verifican que algo no ocurra. También se registró la corrida contra la implementación anterior (`FieldError` por `activo`) y la corrección del fixture. | [Pruebas_FRoja_Inventario_20.md](../pruebas/Pruebas_FRoja_Inventario_20.md) |
| Implementación | Código presentado al autor y aprobado, con los cambios pedidos (sección 2). | — |
| Fase verde | **434 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_21.md](../pruebas/Pruebas_FVerde_Inventario_21.md) |
| Mutación | 49 mutaciones, 41 detectadas. **Los 40 casos fallan con una mutación de su propia regla.** Las 8 no detectadas: M13 corresponde al orden, que se decidió no verificar (D-94); las otras 7 son reglas que las pruebas no cubren o no pueden distinguir (sección 6). | [Pruebas_Mutacion_Inventario_4.md](../pruebas/Pruebas_Mutacion_Inventario_4.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/inventario.py` | Controla el permiso: sin él, muestra `sin_acceso.html`. Lista solo los activos (`baja=False`), ordenados por nombre, de a 15 por página. Filtros por tipo, marca, modelo, tamaño y estado, con los valores del modelo, y búsqueda por `cod_producto` o nombre (contiene, sin distinguir mayúsculas). La categoría en cascada se lee con `leer_categorias` y `buscar_categoria`: cada nivel se toma solo si es una subcategoría activa del anterior. Se filtra por el nivel más específico, con sus subcategorías (`obtener_subcategorias`). Las opciones de los filtros son solo las activas; en categoría, solo las raíz. Al filtrar con HTMX devuelve `_respuesta_filtrado.html`. |
| `apps/usuarios/servicios.py` | El permiso `inventario.ver_inventario`, para el gerente y el empleado. |
| `apps/usuarios/templatetags/__init__.py`, `permisos.py` (nuevos) | El filtro de plantilla `tiene_permiso`, que consulta la misma función que las vistas. |
| `templates/sin_acceso.html` (nueva) | La página "No tiene acceso a …", con el menú lateral, reutilizable por otras pantallas. |
| `templates/partials/sidebar.html` | El botón de Inventario se muestra solo con el permiso. |
| `inventario/partials/_filtro_categorias.html` (nueva) | Los tres desplegables de la cascada. Los de subcategoría quedan encogidos y deshabilitados mientras no tienen opciones. |
| `inventario/partials/_respuesta_filtrado.html` (nueva) | La respuesta al filtrar: la tabla, más los desplegables y el contador, que HTMX reemplaza por su id (`hx-swap-oob`). |
| `inventario/inventario.html` | Filtros reorganizados según el diseño del autor: tipo y búsqueda; la cascada de categorías; y la grilla de marca, modelo, estado y tamaño. Valores del modelo e ids; sin botón "Buscar"; "Limpiar filtros" también vacía las subcategorías. El contador muestra "N productos". |
| `inventario/partials/_tabla_productos.html` | Nombres del modelo actual (`cod_producto`, `producto_origen`) y sus estados. Precios con formato "2.240,00". Cantidad de reposición en el detalle del empaquetado. |
| `static/css/inventario.css` | Estilos de la cascada. |

En los archivos nuevos y en las partes modificadas, los comentarios explican lo que hace el código, sin referencias a la documentación.

## 5. Problemas encontrados

| Problema | Solución |
|---|---|
| El fixture de las pruebas repetía `es_fraccionable` (fase roja). | Se corrigió, con la aprobación del autor. |
| Al implementar, fallaron CP-167 y CP-168: sus resultados esperados omitían productos que sí contienen el texto buscado ("Destornillador" contiene "torni"; "TOR001" contiene "R00"). Primero se propuso cambiar los datos de prueba, pero el autor indicó que coincidir es el funcionamiento correcto. | Se agregaron esos productos a los resultados esperados (aprobado por el autor). |
| CP-155: el empleado y el cajero compartían el cliente de pruebas, y la sesión del cajero pisaba la del empleado. | El cajero usa un cliente propio (aprobado por el autor). |
| Las plantillas nuevas se habían creado en la propuesta antes de consultarlas. | Se explicaron sus motivos y sus alternativas, y el autor las aprobó. |
| El primer catálogo de mutaciones (M01 a M44) dejó 6 casos sin una mutación de su regla. | Se agregaron las mutaciones M45 a M49. |

## 6. Hallazgos de la verificación por mutación (a decisión del autor)

Siete reglas implementadas no las detecta ninguna prueba:

| Mutación | Regla | Motivo |
|---|---|---|
| M16 | La tabla muestra el estado de stock. | CP-157 busca "stock bajo" en toda la página, que siempre lo incluye como opción del filtro por estado. Lo mismo pasa con la marca, el modelo y el tamaño que busca. |
| M38, M39 | El modelo y el tamaño ofrecen solo los activos. | El inventario de prueba de CP-171 no tiene modelos ni tamaños dados de baja. |
| M22 | Se descarta una subcategoría que no es hija de la categoría elegida. | Ningún caso lo pide. |
| M23 | No se filtra por una categoría dada de baja. | Ningún caso lo pide. |
| M42 | Los desplegables devueltos reemplazan a los anteriores (`hx-swap-oob`). | CP-172 no verifica esa marca. |
| M43 | Al filtrar se actualiza el contador del encabezado. | Ningún caso lo verifica. |

No se cambió ninguna prueba en este registro. El autor pidió cubrirlas todas: se resolvió en [IMPL-034](IMPL-034_cobertura_lista_y_comentarios.md).

## 7. Resultado obtenido y estado de los casos de prueba

Se actualizaron, a partir de la fase verde 21, las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas. Se regeneraron con sus generadores, y solo cambiaron esas dos columnas:

| Documento | Aprobados | Pendientes |
|---|---|---|
| [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md) (CP-01 a CP-127) | 118 | 9 (integraciones con módulos todavía no implementados) |
| [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (CP-128 a CP-173) | 46 | 0 |

## 8. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **434 pasan, 0 fallan, 12 omitidas** (fase verde 21). |
| `ruff check` (archivos del paso) | Sin observaciones. |

## 9. Próximo paso

Paso 3: el alta de productos, con el acuerdo del autor.
