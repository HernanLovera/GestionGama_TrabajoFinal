# IMPL-044: fraccionamiento de productos (paso 7)

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); usuarios (permisos) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (18/10/2026): decisiones, pruebas, fase roja, implementación y elementos nuevos |
| **Decisiones** | D-69, D-70, D-72, D-75, D-78 y D-129 a D-138 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-248 a CP-268 (50 casos que se ejecutan y 1 de integración, omitido) |
| **Documentación** | CU-25, CO-28, CO-29, DSS de CU-25, DSD de CO-28 y CO-29, RF-03, RF-04, RF-20, RF-21, RNF-10 |

---

## 1. Qué se resolvió

El paso 7 del orden acordado: el fraccionamiento de paquetes de un producto empaquetado fraccionable desde la pantalla del inventario (CU-25). La operación del modelo (`fraccionar()`, que descuenta los paquetes, suma lo obtenido al fraccionado, inicia la reposición automática si el paquete queda bajo su umbral y devuelve la propuesta de lotes) ya estaba implementada y probada.

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-129 | Mismo flujo que los pasos anteriores: "Guardar" valida y pregunta si está seguro de fraccionar N paquetes del producto; si el paquete queda por debajo de su umbral, advierte que se iniciará la reposición automática; "Cancelar" vuelve con la cantidad; "Confirmar" fracciona. |
| D-130 | Los pedidos identifican al empaquetado (CO-28): las URL reciben su id. |
| D-131 | El botón de fraccionar está únicamente en los empaquetados fraccionables, después de los de edición y baja ("Fraccionar paquetes de X"). El autor corrigió su primera indicación (en los fraccionados). |
| D-132 | Permiso `inventario.fraccionar_producto`, para el gerente y el empleado. |
| D-133 | Inexistente o dado de baja: "El producto no existe". Fraccionado o empaquetado no fraccionable: "El producto es no fraccionable". |
| D-134 | Sin stock: "No hay paquetes disponibles para fraccionar", sin pedir la cantidad (también si se envía una). |
| D-135 | Después de fraccionar, la pantalla se recarga con Se fraccionaron N paquetes de "X" con éxito (en singular con 1 paquete), o que no se pudo. |
| D-136 | Una notificación, "Fraccionamiento de producto". Éxito: N paquetes de "X" → M unidades (o kg) de "Y". Falla (`detalle_falla`): Se intentó fraccionar N paquetes de "X". El stock no cambió. |
| D-137 | La propuesta de lotes se conecta con la carga de lotes (CU-91) al adaptar el módulo de descuentos; hasta entonces, CP-268 queda omitido. |
| D-138 | El formulario muestra los paquetes disponibles, el contenido de cada paquete y lo que se obtiene por cada uno (cantidades sin decimales de más, con coma decimal), y valida la cantidad; el error de stock informa los paquetes disponibles. |

Otras decisiones del autor en la implementación: el nombre `validar_operacion_fraccionar` para la función que controla los pedidos; las rutas de las URL pasan a `productos/<pk>/fraccionar/…` (los nombres no cambian); `formatear_decimal` usa coma decimal (pendiente de D-78); y el texto del error de stock, que el autor escribió: "La cantidad a fraccionar supera el stock disponible. (Hay N paquetes disponibles)."

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 21 CP: 50 casos y uno de integración omitido (D-52). Aprobados por el autor; CP-251 se ajustó cuando el autor corrigió la ubicación del botón. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (secciones 16 y 17) |
| Fase roja | En una copia, con las cuatro vistas anteriores vaciadas y el botón quitado: **48 de 50 fallan por su regla**; 2 verifican que algo no ocurra. Contra la implementación anterior pasaban 6. | [Pruebas_FRoja_Inventario_31.md](../pruebas/Pruebas_FRoja_Inventario_31.md) |
| Implementación | Verificada primero en una copia, presentada al autor y aprobada, con sus cambios (nombre de la función y texto del error). | — |
| Fase verde | **669 pasan, 0 fallan, 14 omitidas.** No hizo falta corregir ninguna prueba. | [Pruebas_FVerde_Inventario_32.md](../pruebas/Pruebas_FVerde_Inventario_32.md) |
| Mutación | 50 mutaciones, 45 detectadas; 48 de 50 casos fallan con una mutación de su propia regla. Hallazgos en la sección 5. | [Pruebas_Mutacion_Inventario_14.md](../pruebas/Pruebas_Mutacion_Inventario_14.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/productos.py` | `validar_operacion_fraccionar()` (nueva: permiso, producto existente y activo, empaquetado fraccionable, con stock) y las vistas `fraccionar_producto`, `confirmar_fraccionar` (con la advertencia del umbral), `volver_fraccionar` y `aplicar_fraccionar` (fracciona con `paquete.fraccionar()` dentro de `ejecutar_operacion`, con `detalle_falla`, y recarga la pantalla). Se quitaron `obtener_fraccionado` y `contexto_fraccionar`, que buscaban con `activo`. |
| `apps/inventario/forms.py` | `FraccionarForm` rehecho: campo `cantidad_a_fraccionar` (CO-29), entero de al menos 1 que no supere los paquetes disponibles. |
| `apps/inventario/models.py` | `formatear_decimal` con coma decimal. |
| `apps/usuarios/servicios.py` | Permiso provisorio `inventario.fraccionar_producto` (gerente y empleado). |
| `apps/inventario/urls.py` | Rutas `productos/<pk>/fraccionar/…`, con el id del empaquetado. |
| `_modal_fraccionar.html` | Rehecho: estado de aviso y formulario con los datos del paquete. Se quitó la vista previa en JavaScript. |
| `_tabla_productos.html` | El botón de fraccionar, solo en los empaquetados fraccionables y con el permiso, después de baja. Los fraccionados ya no lo tienen. |
| Pruebas | `test_vistas_fraccionar.py` (CP-248, CP-250 a CP-268) y CP-249 en `apps/usuarios/tests/test_servicios.py`. |

## 5. Hallazgos de la verificación por mutación (a decisión del autor)

| Mutación | Regla |
|---|---|
| M22 | Ningún caso muestra una cantidad con decimales (coma decimal). |
| M31 | Ningún caso pide la confirmación de 1 paquete (singular). |
| M42 | Ningún caso obtiene 1 unidad ("1 unidad" en el detalle, agregado por la implementación). |
| M38 y M49 | Equivalentes: la cantidad se controla en el formulario y en el modelo al confirmar. |

No se cambió ninguna prueba en este registro: el autor decidió sobre los hallazgos y se resolvieron en [IMPL-045](IMPL-045_hallazgos_del_fraccionamiento.md).

## 6. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **669 pasan, 0 fallan, 14 omitidas** (fase verde 32). |
| `ruff check` (archivos de Python modificados) | Sin observaciones. |
