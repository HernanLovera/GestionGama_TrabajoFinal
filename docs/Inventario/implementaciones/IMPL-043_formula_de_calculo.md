# IMPL-043: modificación de la fórmula de cálculo (paso 6)

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); común (anuncio de operaciones); usuarios (permisos) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (18/10/2026): decisiones, pruebas, fase roja, implementación y elementos nuevos |
| **Decisiones** | D-45, D-65, D-79 y D-120 a D-128 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-233 a CP-247 (31 casos) |
| **Documentación** | CU-23, CU-24, CO-25, CO-26, CO-27, DSS de CU-24, DSD de CO-25 a CO-27, RF-06, RF-20, RF-21, RNF-10 |

---

## 1. Qué se resolvió

El paso 6 del orden acordado: la modificación de la fórmula de cálculo de los precios de venta desde la pantalla del inventario (CU-24), con la contraseña del gerente y el recálculo de todos los precios (CU-23). La operación del modelo (`FormulaCalculo.modificar()`, con el recálculo y el control del precio máximo) ya estaba implementada y probada.

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-120 | Mismo flujo que los pasos anteriores, con la contraseña en la confirmación: "Guardar" valida y muestra la nueva expresión, el aviso de que cambian todos los precios y la contraseña; "Cancelar" vuelve con los parámetros (URL nueva `volver_formula`); "Confirmar" verifica la contraseña y aplica. |
| D-121 | Permiso `inventario.modificar_formula`, solo para el gerente. Sin él, el botón no aparece y los pedidos informan que no tiene acceso; la fórmula vigente la ven todos. |
| D-122 | Contraseña incorrecta: se vuelve a la confirmación con el error y los parámetros, sin aplicar; sin límite de intentos; no se anuncia. |
| D-123 | Precio de venta superior al máximo: se vuelve al formulario con el error que nombra el producto y los parámetros, sin aplicar; no se anuncia. |
| D-124 | Después de aplicar, la pantalla se recarga con el mensaje de éxito o que no se pudo, arriba de la lista. |
| D-125 | Una notificación, "Modificación de fórmula de cálculo". Detalle del éxito: "IVA X %, ganancia Y %. Se actualizaron los precios de todos los productos según la nueva fórmula." Detalle de la falla: "Se intentó aplicar IVA X %, ganancia Y %. La fórmula y los precios no cambiaron." |
| D-126 | El formulario valida que los parámetros estén completos y sean enteros (textos del DSD de CO-26), el IVA entre 1 y 99 y la ganancia de 1 o más ("El IVA debe estar entre 1 y 99.", "La ganancia debe ser mayor o igual a 1."); el modelo los vuelve a controlar. |
| D-127 | La expresión se muestra como (100% + 21% + 103%) / 100 = 2,24: factor con dos decimales y coma decimal. |
| D-128 | Se quitan `bloquear_durante_recalculo` y el módulo `bloqueo`: el recálculo es una sola transacción. Requisito anotado para el módulo de ventas: registrar cada venta en una sola transacción que reserve sus productos (`select_for_update`) y tome los precios de esa lectura. |

Otras decisiones del autor en la implementación: aprobar las funciones nuevas `validar_pedido_de_formula` y `pedir_contrasena`, y el argumento opcional `detalle_falla` de `ejecutar_operacion`, que se mantiene para esta notificación (en las demás operaciones el detalle solo identifica sobre qué se operó, así que sirve igual para el éxito y la falla).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 15 CP: 31 casos. Aprobados por el autor, con dos ajustes pedidos sobre el detalle de la notificación de falla. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (sección 15) |
| Fase roja | En una copia, con las tres vistas anteriores vaciadas, el botón quitado y "Cancelar" agregada vacía: **29 de 31 fallan por su regla**; 2 verifican que algo no ocurra. Contra la implementación anterior pasaban 15. | [Pruebas_FRoja_Inventario_30.md](../pruebas/Pruebas_FRoja_Inventario_30.md) |
| Implementación | Verificada primero en una copia, presentada al autor y aprobada. | — |
| Fase verde | **619 pasan, 0 fallan, 13 omitidas.** No hizo falta corregir ninguna prueba. | [Pruebas_FVerde_Inventario_31.md](../pruebas/Pruebas_FVerde_Inventario_31.md) |
| Mutación | 47 mutaciones, **47 detectadas. Los 31 casos fallan con una mutación de su propia regla.** `detalle_falla` queda cubierto en sus dos ramas (CP-247 y CP-130). | [Pruebas_Mutacion_Inventario_13.md](../pruebas/Pruebas_Mutacion_Inventario_13.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/formula.py` | Rehecho: `validar_pedido_de_formula()` (nueva, controla el permiso), `pedir_contrasena()` (nueva, arma la confirmación con la expresión nueva, el aviso y la contraseña), y las vistas `modificar_formula`, `confirmar_formula`, `volver_formula` (nueva) y `aplicar_formula` (verifica la contraseña, aplica con `FormulaCalculo.modificar()` dentro de `ejecutar_operacion`, vuelve al formulario si un precio superaría el máximo y recarga la pantalla). |
| `apps/inventario/forms.py` | `FormulaForm` rehecho como formulario común: recibe la fórmula, trae los parámetros vigentes y valida tipo y rangos. `ConfirmacionContrasenaForm`: textos "La contraseña es obligatoria." y "La contraseña es incorrecta.". |
| `apps/inventario/models.py` | `FormulaCalculo.expresion`: factor con dos decimales y coma decimal. |
| `apps/comun/operaciones.py` | `ejecutar_operacion` acepta `detalle_falla` (opcional): el detalle que se anuncia si la operación falla de forma inesperada. Sin él, se usa `detalle`, como antes. |
| `apps/usuarios/servicios.py` | Permiso provisorio `inventario.modificar_formula`, solo para el gerente. |
| `apps/inventario/urls.py` | La URL `volver_formula`. |
| `_modal_formula.html` | Rehecho: estado de aviso, la fórmula vigente, la vista previa con coma decimal y los errores (también el general del precio máximo). |
| `inventario.html` | El botón de la fórmula, solo con el permiso; el factor con coma decimal. |
| Bloqueo durante el recálculo | Eliminados `apps/inventario/bloqueo.py`, `bloquear_durante_recalculo` (en `views/comunes.py`, con sus imports), sus usos en `views/productos.py` y `views/umbral.py`, y el estilo `.aviso-bloqueo` de `modales.css`. |
| Pruebas | `test_vistas_formula.py` (CP-233, CP-235 a CP-247) y CP-234 en `apps/usuarios/tests/test_servicios.py`. |

## 5. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 31: 237 aprobados y 10 pendientes (las integraciones con módulos todavía no implementados).

## 6. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **619 pasan, 0 fallan, 13 omitidas** (fase verde 31). |
| `ruff check` (archivos de Python modificados) | Sin observaciones. |

## 7. Próximo paso

Paso 7: fraccionar productos (CU-25).
