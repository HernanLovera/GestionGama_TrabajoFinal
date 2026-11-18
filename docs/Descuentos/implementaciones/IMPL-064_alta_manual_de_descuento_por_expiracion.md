# IMPL-064: alta manual del descuento por expiración (paso 10)

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos (formulario, vistas, URL, pantalla de descuentos y ventana del alta manual) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/10/2026): decisiones, pruebas e implementación |
| **Decisiones** | D-228 a D-233 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)); se apoyan en D-164, D-219, D-220 y D-224 |
| **Pruebas** | CP-436 a CP-446 (30 casos) y CP-447 (omitida hasta el paso 11) |
| **Documentación** | CU-119 (alta manual, sección 6.6.13 del TF actualizado el 22/10/2026), CO-134 y CO-135 y sus DSD; RNF-05, RNF-10, RF-20, RF-21; D-149, D-153 a D-155 |

---

## 1. Qué se resolvió

El paso 10 del plan del módulo: el alta manual del descuento por expiración, desde el botón "Agregar desc." de la pestaña por expiración de la pantalla de descuentos. Sirve, por ejemplo, para el producto al que se le canceló el alta automática (paso 9). Reemplaza el alta manual anterior al trabajo con pruebas, que buscaba el producto con sugerencias y pedía confirmación en dos pasos.

Antes de empezar, el autor actualizó el TF y el modelo relacional:

- **Numeración:** el alta manual vuelve a ser el CU-119, y el CU-93 es la baja.
- **Activar y desactivar** son solo para el plazo.
- **Relación con el producto:** `DescPorExpiracion.id_producto` ya no es único y es una relación de muchos a uno.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-228 a D-233).

- **Qué productos se ofrecen (D-228).** Un producto no puede tener al mismo tiempo más de un descuento por expiración sin dar de baja. "Sin descuento", y "sin un descuento activo" en el TF, significa sin uno que no esté dado de baja, como dice D-164. El autor dejó en el TF la palabra "activo" con ese sentido, aunque reconoce que es ambigua.
- **La ventana (D-229).** Un desplegable con los productos admitidos y un solo paso, como el alta automática. El botón aparece y la ventana responde solo con el permiso de D-220. "Cancelar" y la cruz cierran sin avisar al servidor.
- **Sin productos (D-230).** La ventana de aviso común informa que no hay productos.
- **Al confirmar y lotes (D-231).** Como en el paso 9. La carga de lotes de un producto con stock queda como CP-447, omitida hasta el paso 11.
- **Errores (D-232).** Cada error va en su campo; uno del producto, en el campo del producto.
- **Nombres (D-233).** Se conservan `agregar_expiracion` y `aplicar_expiracion`, y se eliminan las URL del alta anterior.

El autor eligió el desplegable en lugar de un buscador con sugerencias, y mantuvo el alta en un solo paso, como el DSD de CO-135.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 12 CP nuevos (CP-436 a CP-447) con su documentación y la sección de cambios al TF. Aprobados por el autor. Durante la fase roja se corrigió un error de la propia prueba: el parámetro de la ayuda `formulario` se llamaba igual que un campo, y se renombró a `elegido`. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md), sección 15 |
| Fase roja | En una copia con las vistas del alta anterior vaciadas: **29 de 31 casos fallan por su regla**. Uno pasa porque el botón ya se mostraba siempre; el caso sin el permiso sí falla. CP-447 está omitida. | [Pruebas_FRoja_Descuentos_12.md](../pruebas/Pruebas_FRoja_Descuentos_12.md) |
| Implementación | Verificada en una copia (1061 pasan) y aprobada. | — |
| Fase verde | **1061 pasan, 0 fallan, 10 omitidas.** | [Pruebas_FVerde_Descuentos_11.md](../pruebas/Pruebas_FVerde_Descuentos_11.md) |
| Mutación | 19 mutaciones, 18 detectadas. M15 es equivalente: los días de anticipación se validan dos veces, como M16 del paso 9. | [Pruebas_Mutacion_Descuentos_11.md](../pruebas/Pruebas_Mutacion_Descuentos_11.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/forms.py` | `DescPorExpiracionManualForm` (independiente): desplegable `producto` con los productos activos y expirables sin un descuento por expiración no dado de baja, ordenados por nombre y mostrados como "Nombre (CÓDIGO)", más nombre, porcentaje y días de anticipación, con `agregar_errores`. Se quitan `DescuentoExpiracionForm`, `buscar_productos_expirables` y `resolver_producto`, que solo usaba el alta anterior. |
| `apps/descuentos/views/expiracion.py` | `agregar_expiracion` controla el permiso y abre la ventana; si no hay productos, muestra el aviso. `aplicar_expiracion` controla el permiso, crea el descuento con `ejecutar_operacion` y `DescPorExpiracion.crear`, informa los errores en su campo y recarga la pantalla. Se quitan `buscar_producto_expirable`, `confirmar_expiracion`, `volver_expiracion`, `_producto_seleccionado`, `_contexto_expiracion` y la constante de la plantilla de sugerencias. |
| `apps/descuentos/urls.py` | Se quitan las URL `buscar_producto_expirable`, `confirmar_expiracion` y `volver_expiracion`. |
| `descuentos.html` | El botón "Agregar desc." de la pestaña por expiración aparece solo con el permiso. |
| `_modal_agregar_expiracion.html` | Reescrita: el desplegable, los tres campos, "Confirmar" y "Cancelar". |
| `_sugerencias_expirables.html` | Eliminada. |
| Pruebas | Nuevo: `apps/descuentos/tests/test_vistas_alta_manual_expiracion.py`. |

Lo demás del código anterior de expiración (lotes y modificación) queda para los pasos 11 a 13.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1061 pasan, 0 fallan, 10 omitidas** (fase verde 11; la nueva es CP-447). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-436 a CP-446, aprobados a partir de la fase verde 11. CP-447 queda pendiente hasta el paso 11, igual que CP-435.

## 7. Próximo paso

El paso 11 del plan: la carga y modificación de lotes (CU-91) con DEP-07b y la propuesta al fraccionar. Ese paso activa CP-435 y CP-447 y cierra CP-268 de inventario.

Queda pendiente para el paso 14 una contradicción del TF actualizado. El CU-93 y el RNF-05 permiten la baja manual del descuento por expiración solo si no participó en ventas, mientras que D-163 la permite siempre, porque es lógica.
