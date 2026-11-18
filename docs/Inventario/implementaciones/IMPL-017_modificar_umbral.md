# IMPL-017: `modificar_umbral()`

| | |
|---|---|
| **Fecha** | 12/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (dos casos ampliados) e implementación de una operación del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (12/10/2026) |
| **Decisiones** | D-41, D-47, D-60, D-61, D-64 (nueva) |
| **Pruebas** | CP-68 y CP-69 (ampliados) |
| **Documentación** | CU-26, CO-31, DSD CO-31, RF-03 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Qué devuelve | El producto actualizado, como indica el DSD de CO-31 (`unProductoEmpaquetado`) (**D-64**). La primera propuesta del autor era devolver solo el estado. Se señaló que el estado "Sin stock" no alcanza para saber si el stock quedó por debajo del umbral (stock 0 con umbral 0 contra stock 0 con umbral 50). Devolviendo el producto, `:Sistema` tiene el estado, el stock y el umbral. |
| Pregunta por la reposición (CU-26 paso 6) | La hace `:Sistema` (la vista) después de recibir el producto, comparando stock y umbral. El modelo no pregunta ni inicia la reposición (D-41). Se programará y probará con la vista de modificar umbral. |
| Mensajes de error del DSD | El DSD muestra mensajes propios ("el umbral mínimo es obligatorio", etc.) que da `:Sistema`. Se ajustarán con la vista. Las pruebas verifican el campo del error, no el texto. |
| Error de validación | El objeto se recarga desde la base, igual que en `modificar()`. |
| Método de trabajo | Casos de prueba presentados y aprobados antes de integrarlos; operación vacía primero. |

---

## 2. Pruebas

| CP | Cambio |
|---|---|
| CP-68 | Verifica además que se devuelva el producto, con umbral 50 y estado "Stock bajo". La precondición pasa a describir solo el estado del sistema (TOR001 con stock 40, umbral 10, "Stock ideal"). |
| CP-69 | Verifica que, después de un rechazo, el umbral siga en 10 tanto en el objeto como en la base. La precondición pasa a describir solo el estado del sistema. |

En el documento de pruebas se registraron los dos casos y la decisión D-64.

---

## 3. Implementación (`apps/inventario/models.py`)

`ProductoEmpaquetado.modificar_umbral(umbral_minimo)`:
1. Asigna el umbral.
2. Guarda dentro de una transacción. `save()` valida el valor (obligatorio, entero ≥ 0: D-60, D-61), recalcula el estado y vuelve a guardar el fraccionado, si lo tiene.
3. Si la validación falla, recarga el objeto desde la base y vuelve a lanzar el error.
4. Devuelve el producto (`self`).

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_8](../pruebas/Pruebas_FRoja_Inventario_8.md)), con la operación vacía | CP-68 falló con `assert None == <ProductoEmpaquetado TOR001 …>`; CP-69 con `assert 10 == 0` y `DID NOT RAISE ValidationError`. Pasan 197 casos. |
| Fase verde 6 ([Pruebas_FVerde_Inventario_6](../pruebas/Pruebas_FVerde_Inventario_6.md)), con la implementación | **202 pasan** (antes 197), 63 fallan, 7 omitidas. |
| CP-98 (caso "modificar umbral") | Sigue fallando porque falta importar DEP-05; se resuelve con `descontar_stock()`. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

---

## 5. Problemas encontrados

Ninguno en la implementación. Durante la planificación se detectó que devolver solo el estado de stock no permitía decidir la pregunta del paso 6 en todos los casos. Se resolvió devolviendo el producto, según el DSD.

---

## 6. Próximo paso

Siguiente operación del método a, a definir por el autor. Quedan pendientes: `unidades_al_fraccionar()`, `descontar_stock()`, `aumentar_stock()`, `sincronizar_con_origen()`, las operaciones de `FormulaCalculo` y el campo del error de nombre repetido.
