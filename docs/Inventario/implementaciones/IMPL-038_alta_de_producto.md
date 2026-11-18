# IMPL-038: alta de producto empaquetado y de su fraccionado (paso 3)

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); usuarios (punto de contacto) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/10/2026): decisiones, pruebas, fase roja, implementación, elementos nuevos y corrección de CP-193 |
| **Decisiones** | D-58, D-104 y D-105 a D-109 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-181 a CP-197 (33 casos) |
| **Documentación** | CU-01, CU-04, el DSS de CU-01, CO-01, CO-02 y sus DSD, RF-01, RF-02, RF-06, RF-20, RF-21, RNF-10 |

---

## 1. Qué se resolvió

El paso 3 del orden acordado: el alta de un producto empaquetado desde la pantalla del inventario y, si es fraccionable, la de su fraccionado. El alta del fraccionado no tiene pantalla propia: la dispara el sistema (CU-04) dentro de `ProductoEmpaquetado.crear()`, la operación del modelo ya implementada y probada, que lo crea en la misma transacción. La pantalla solo pide su código (`cod_fraccionable`) y nombra a los dos productos en el anuncio y en el mensaje.

Antes de este paso se implementó, con su propio ciclo, la regla del modelo de que el código solo admite letras mayúsculas y dígitos (IMPL-037, D-104).

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-105 | Permiso `inventario.alta_producto` (gerente y empleado). Sin él, el botón "Agregar producto" no aparece, y los pedidos del alta informan que no tiene acceso. |
| D-106 | "Agregar" valida y pregunta: ¿Está seguro de que quiere agregar el producto "X"?; "Cancelar" vuelve al formulario con los datos; "Confirmar" registra. |
| D-107 | Después de confirmar, la pantalla se recarga (con sus filtros) y el mensaje aparece arriba de la lista: de éxito, nombrando el producto (o los dos, si es fraccionable) entre comillas, o que no se pudo. Si al confirmar los datos ya no son válidos, se vuelve al formulario con el error, sin recargar. |
| D-108 | Una sola notificación, "Alta de producto", que nombra a los dos productos si es fraccionable. |
| D-109 | El formulario convierte los códigos a mayúsculas. |

Otras decisiones del autor en la implementación:

- **Las validaciones también van en el formulario.** Al presionar "Agregar", el formulario controla todas las reglas de CU-01 paso 6 y sus excepciones, para mostrar los errores antes de la confirmación; al confirmar, el modelo las vuelve a controlar al registrar. Se descartó la propuesta de validar probando el alta con el modelo en una transacción que se deshace.
- **Sin constantes para textos que se usan una vez o en pocos lugares:** el mensaje de formato del código y el nombre del permiso se escriben directamente.
- **Elementos nuevos aprobados:** `agregar_errores()` en el formulario (pasa a sus campos los errores que informe el modelo al registrar) y `nombres_del_alta()` en las vistas.
- **`bloquear_durante_recalculo`** se mantiene en las vistas del alta hasta el paso 6 (fórmula), donde se decide.
- **Sobre la actualización en tiempo real** para otros usuarios (WebSockets o consulta periódica): el autor lo consultó y por ahora no se incorpora.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 17 CP, 33 casos, escritos desde la documentación y las decisiones. Aprobados por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (sección 11) |
| Fase roja | En una copia, con las cuatro vistas anteriores del alta vaciadas y el botón quitado: **31 de 33 fallan por su regla**; 2 verifican que algo no ocurra. Contra la implementación anterior pasaban 15. | [Pruebas_FRoja_Inventario_25.md](../pruebas/Pruebas_FRoja_Inventario_25.md) |
| Implementación | Presentada al autor y aprobada, con los cambios que pidió (sección 2). | — |
| Fase verde | **499 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_26.md](../pruebas/Pruebas_FVerde_Inventario_26.md) |
| Mutación | 51 mutaciones, 44 detectadas. **Los 33 casos fallan con una mutación de su propia regla.** Las 7 no detectadas son reglas sin un caso que las verifique (sección 6). | [Pruebas_Mutacion_Inventario_8.md](../pruebas/Pruebas_Mutacion_Inventario_8.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/forms.py` | `ProductoEmpaquetadoAltaForm`, nuevo: junta los datos con los nombres de `crear()`, solo ofrece clasificaciones activas, convierte los códigos a mayúsculas y valida todas las reglas del alta (obligatorios, tipo y rango, formato y unicidad de los códigos con el nombre y el modelo del producto que ya tiene el código, código del fraccionado, contenido entero si se mide por unidades, precio de venta máximo). Se quitó `codigo_en_uso`, que solo usaba el formulario anterior. |
| `apps/inventario/views/productos.py` | Las cuatro vistas del alta, rehechas: formulario, "Agregar" (valida y pide la confirmación), "Cancelar" (vuelve con los datos), "Confirmar" (registra con `crear()` dentro de `ejecutar_operacion`, anuncia una vez y recarga con `HX-Refresh`). Todas controlan el permiso. |
| `apps/usuarios/servicios.py` | Permiso `inventario.alta_producto` para el gerente y el empleado. |
| `apps/inventario/templates/inventario/inventario.html` | El botón "Agregar producto" solo con el permiso. Los mensajes de las operaciones, arriba de la lista: verdes los de éxito, con el estilo de error los demás. |
| `apps/inventario/templates/inventario/partials/_modal_agregar_producto.html` | Campos con los nombres del modelo (`cod_producto`, `cant_stock`, `cod_fraccionable`), datos opcionales sin exigir (con su valor por defecto como ayuda), nombre de hasta 89 caracteres, aviso de "no tiene acceso" y comentarios sin referencias a la documentación. |
| Pruebas | `test_vistas_alta_producto.py` (CP-181, CP-183 a CP-197) y CP-182 en `test_servicios.py`. |

## 5. Problemas encontrados

| Problema | Solución |
|---|---|
| La primera propuesta validaba probando el alta con el modelo en una transacción que se deshacía; la falla inesperada simulada (CP-197) aparecía en esa prueba previa, fuera de la operación que la anuncia. | Se corrigió, y después el autor decidió que las validaciones vayan en el formulario. |
| CP-193 buscaba el formulario también con un nombre válido, pero la respuesta es la confirmación, que no lo trae. | Se busca el error solo con 90 caracteres (aprobado por el autor). |
| El primer catálogo de mutaciones no rompía las reglas de dos casos (nombre de 89 caracteres válido; "al confirmar, los datos ya no son válidos"). | Se agregaron M50 y M51. |

## 6. Hallazgos de la verificación por mutación (a decisión del autor)

Siete reglas implementadas no las detecta ninguna prueba:

| Mutación | Regla |
|---|---|
| M12 | "Cancelar" controla el permiso de alta (CP-184 no prueba "Cancelar"). |
| M44 | El código del fraccionado debe ser distinto del código del paquete. |
| M45 | No se carga un código de fraccionado en un producto no fraccionable (D-57). |
| M46 | Si se mide por unidades, el contenido por paquete es entero. |
| M47 | El precio de venta resultante no puede superar el máximo (D-59). |
| M48 | La cantidad de reposición es mayor a cero. |
| M49 | El stock no puede ser negativo. |

El modelo sigue controlando M44 a M49 al registrar; lo que no estaba verificado es que el formulario las informe al presionar "Agregar". No se cambió ninguna prueba en este registro: el autor pidió cubrirlas y se resolvió en [IMPL-039](IMPL-039_cobertura_alta_de_producto.md).

## 7. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 26. Resultado: 188 aprobados y 9 pendientes (integraciones con módulos todavía no implementados).

## 8. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **499 pasan, 0 fallan, 12 omitidas** (fase verde 26). |
| `ruff check` (archivos modificados) | Sin observaciones nuevas (quedan dos renglones largos que ya estaban en las vistas de fraccionar). |

## 9. Próximo paso

La decisión del autor sobre los hallazgos de la sección 6. Después, el paso 4: modificar productos.
