# IMPL-055: alta de descuento por plazo (paso 4)

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos (formulario, vistas y plantillas); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/10/2026): decisiones, pruebas, implementación y mutaciones equivalentes |
| **Decisiones** | D-190 a D-195 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-370 a CP-385 (52 casos) |
| **Documentación** | CU-87, su DSS, CO-95 a CO-97 y sus DSD; RNF-04, RNF-10; RF-20, RF-21; D-148, D-149, D-151, D-153 |

---

## 1. Qué se resolvió

El paso 4 del plan del módulo: el alta de un descuento por plazo desde la pantalla de descuentos. El usuario carga el nombre, el porcentaje y las fechas (DD/MM), busca y agrega los productos, guarda, confirma y el descuento queda registrado activo. La pantalla anterior usaba los nombres del modelo viejo y no funcionaba desde el paso 1.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-190 a D-195): el permiso `descuentos.alta_descuento_plazo`, controlado en cada pedido del alta (D-190); el flujo Guardar, confirmación, Cancelar o Confirmar, como el alta de producto (D-191); un campo DD/MM por fecha, con uno o dos dígitos (D-192); la búsqueda y la selección de productos, con quitar como algo solo de la pantalla (D-193); un producto que deja de ser válido rechaza el alta (D-194).

En la implementación el autor además aprobó: el error de la fecha escrito como `mensaje = list(error.values())[0]` (más claro que la versión propuesta); mantener `_contexto_plazo`; y aceptar como equivalentes las mutaciones M21 y M22 (validación duplicada a propósito en el formulario y el modelo, como CP-308).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 16 CP con su documentación y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md) |
| Fase roja | En una copia con las vistas del alta vaciadas: **50 de 52 casos fallan por su regla**. Se corrigió una ayuda de las pruebas cuyo parámetro chocaba con el dato `productos` (no cambia qué se prueba). | [Pruebas_FRoja_Descuentos_6.md](../pruebas/Pruebas_FRoja_Descuentos_6.md) |
| Implementación | Verificada en una copia y aprobada con el cambio en el error de la fecha. | — |
| Fase verde | **915 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Descuentos_5.md](../pruebas/Pruebas_FVerde_Descuentos_5.md) |
| Mutación | 30 mutaciones, 28 detectadas; M21 y M22, equivalentes por decisión del autor. | [Pruebas_Mutacion_Descuentos_5.md](../pruebas/Pruebas_Mutacion_Descuentos_5.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/forms.py` | `DescPorPlazoForm` (reemplaza al formulario anterior del alta), con `agregar_errores()` para los errores que informa el modelo al registrar (los del día o el mes, en el campo de su fecha). `parsear_dia_mes()` usa `validar_fecha()` del modelo y solo acepta "/"; `buscar_productos()` con los nombres del modelo nuevo. Sin la constante `YEAR_REFERENCIA`. |
| `apps/descuentos/views/plazo.py` | Rehechas `agregar_plazo`, `buscar_producto_plazo`, `confirmar_plazo`, `volver_plazo`, `aplicar_plazo` y las funciones `_productos_elegidos` y `_contexto_plazo`; nueva `seleccionar_producto_plazo`. Todas controlan el permiso; el registro, con `DescPorPlazo.crear()` a través de `ejecutar_operacion`. Las demás vistas del archivo se rehacen en sus pasos. |
| `apps/descuentos/urls.py` | URL `seleccionar_producto_plazo`. |
| `_modal_agregar_plazo.html`, `_sugerencias_productos.html` | Campos nuevos; elegir una sugerencia agrega el producto (sin el botón "+"); quitar un producto, con una función de JavaScript que borra su fila. |
| `_lista_productos_plazo.html` (nueva) | La lista de productos del alta, con el campo oculto de cada uno y el error; es también la respuesta al seleccionar. |
| `descuentos.html` | El botón "Agregar desc." solo con el permiso; los mensajes de las operaciones arriba de la lista. |
| `apps/usuarios/servicios.py` | Permiso `descuentos.alta_descuento_plazo` (gerente y empleado). |
| Pruebas | `apps/descuentos/tests/test_vistas_alta_plazo.py` (nuevo). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **915 pasan, 0 fallan, 9 omitidas** (fase verde 5). |
| Revisión manual | Hecha por el autor (20/10/2026), después de las correcciones de [IMPL-056](IMPL-056_seleccion_de_productos_en_el_alta.md). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-370 a CP-385, aprobados a partir de la fase verde 5.

## 7. Próximo paso

El paso 5 del plan: modificar un descuento por plazo (CU-88).
