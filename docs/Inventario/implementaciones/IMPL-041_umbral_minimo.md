# IMPL-041: modificación del umbral mínimo (paso 5)

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); proveedores (punto de contacto) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17 y 18/10/2026): decisiones, pruebas, fase roja, implementación y elementos nuevos |
| **Decisiones** | D-11, D-41, D-52, D-64, D-70 y D-115 a D-119 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-217 a CP-232 (34 casos que se ejecutan y 1 de integración, omitido) |
| **Documentación** | CU-26, CO-30, CO-31 y su DSD, RF-01, RF-03, RF-20, RF-21, RNF-10, DEP-05 |

---

## 1. Qué se resolvió

El paso 5 del orden acordado: la modificación del umbral mínimo de un producto empaquetado desde la pantalla del inventario (CU-26), con la pregunta por la reposición cuando el stock queda por debajo del umbral nuevo. La operación del modelo (`modificar_umbral()`) ya estaba implementada y probada.

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-115 | Mismo flujo que el alta y la modificación: "Guardar" valida y pregunta si está seguro; "Cancelar" vuelve con el valor (URL nueva `volver_umbral`); "Confirmar" guarda. |
| D-116 | El umbral es un dato del producto: alcanza con el permiso `inventario.modificar_producto`. |
| D-117 | Si el stock quedó por debajo del umbral nuevo, después de guardar se pregunta si desea iniciar la reposición. "No" recarga; "Sí" (URL nueva `iniciar_reposicion_desde_umbral`, nombre elegido por el autor) le avisa a proveedores con el mismo punto de contacto de la reposición automática y recarga, mientras el proceso sigue en proveedores. Fraccionado, inexistente o dado de baja: "no existe". |
| D-118 | La pantalla se recarga con el mensaje de éxito (después de la pregunta, si la hubo) o que no se pudo. Si el aviso a proveedores falla, el umbral no se deshace y se muestra el éxito: la falla de la reposición la notifica proveedores a los usuarios. |
| D-119 | El formulario trae el umbral vigente y valida los tres errores del DSD; una sola notificación, "Modificación de umbral mínimo". |

Otras decisiones del autor en la implementación: el nombre de la función que controla los pedidos del umbral (`validar_pedido_de_umbral`, elegido entre varias opciones); escribir directamente la recarga de la pantalla en cada lugar, sin una función propia; y aprobar el registro en el log (`logger`) de una falla del aviso a proveedores.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 16 CP: 34 casos y uno de integración omitido (D-52). Aprobados por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (secciones 13 y 14) |
| Fase roja | En una copia, con las tres vistas anteriores vaciadas, el botón quitado y las piezas nuevas agregadas vacías: **33 de 34 fallan por su regla**; 1 verifica que algo no ocurra. Contra la implementación anterior pasaban 11. | [Pruebas_FRoja_Inventario_28.md](../pruebas/Pruebas_FRoja_Inventario_28.md) |
| Implementación | Presentada al autor y aprobada, con los cambios que pidió. | — |
| Fase verde | **587 pasan, 0 fallan, 13 omitidas** (las 12 integraciones anteriores y CP-232). No hizo falta corregir ninguna prueba. | [Pruebas_FVerde_Inventario_29.md](../pruebas/Pruebas_FVerde_Inventario_29.md) |
| Mutación | 36 mutaciones, 35 detectadas. **Los 34 casos fallan con una mutación de su propia regla.** La no detectada es un límite sin caso propio (sección 5). | [Pruebas_Mutacion_Inventario_11.md](../pruebas/Pruebas_Mutacion_Inventario_11.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/forms.py` | `UmbralForm`, rehecho: recibe el producto, trae el umbral vigente y valida que esté completo y sea un entero mayor o igual a 0, con los mensajes del DSD. |
| `apps/inventario/views/umbral.py` | Rehecho: `validar_pedido_de_umbral()` (nueva, aprobada) controla el permiso y que el producto exista, esté activo y sea un empaquetado; las vistas `editar_umbral`, `confirmar_umbral`, `volver_umbral` (nueva), `aplicar_umbral` (guarda con `modificar_umbral()` dentro de `ejecutar_operacion`; pregunta por la reposición si el stock quedó por debajo, o recarga) e `iniciar_reposicion_desde_umbral` (nueva: avisa a proveedores con `iniciar_reposicion_automatica` y recarga; si el aviso falla, lo registra en el log). Se quitó la función anterior `obtener_empaquetado`, que buscaba con `activo`. |
| `apps/inventario/urls.py` | Las URL `volver_umbral` e `iniciar_reposicion_desde_umbral`. |
| `_modal_umbral.html` | Tres estados: aviso con "Cerrar", la pregunta por la reposición con "Sí" y "No", y el formulario. Comentarios sin referencias a la documentación. |
| `_tabla_productos.html` | El botón del umbral, solo con el permiso de modificar productos. |
| Pruebas | `test_vistas_umbral.py` (CP-217 a CP-232). |

## 5. Hallazgo de la verificación por mutación (a decisión del autor)

| Mutación | Regla |
|---|---|
| M27 | La pregunta por la reposición aparece solo si el stock queda **por debajo** del umbral nuevo; con el stock igual al umbral no debe preguntar (D-11). Ningún caso prueba ese límite. |

No se cambió ninguna prueba en este registro: el autor pidió cubrirlo y se resolvió en [IMPL-042](IMPL-042_limite_de_la_pregunta_de_reposicion.md).

## 6. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 29: 222 aprobados y 10 pendientes (las integraciones con módulos todavía no implementados, entre ellas CP-232).

## 7. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **587 pasan, 0 fallan, 13 omitidas** (fase verde 29). |
| `ruff check` (archivos modificados) | Sin observaciones nuevas (quedan los renglones largos que ya estaban en `urls.py`). |

## 8. Próximo paso

La decisión del autor sobre el hallazgo de la sección 5. Después, el paso 6: la fórmula de cálculo (CU-23 y CU-24).
