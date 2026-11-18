# IMPL-023: `aumentar_stock()`

| | |
|---|---|
| **Fecha** | 14/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (dos casos ampliados) e implementación de una operación del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (14/10/2026) |
| **Decisiones** | D-20, D-37, D-69 |
| **Pruebas** | CP-74 y CP-75 (ampliados) |
| **Documentación** | CU-25 paso 6, CO-29, DSD CO-29 (`aumentarStock`) |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Alcance | `aumentar_stock()` solo suma stock al fraccionado. No avisa nada al módulo de descuentos: al fraccionar, la interacción con los lotes la hace `fraccionar()` (DSD CO-29 corregido por el autor). |
| Qué devuelve | El producto, como indica el DSD de CO-29 (`unProductoFraccionado`). |
| Error de la cantidad | Con la etiqueta `cant_stock`, para que todos los errores de la operación queden en el mismo campo. |
| Carga de lotes en aumentos manuales (CP-103 a CP-105) | Fuera de este paso: se replantea en un paso propio. |
| Revisión previa de la documentación | El autor subió versiones corregidas del TF y del modelo relacional. La §8 del documento de pruebas se reescribió con solo los cambios pendientes, incluidas las inconsistencias nuevas que se encontraron (RF-06 y CU-23 sobre el redondeo, CO-103, CU-25, CO-02, DSD CO-104, CO-06). |

---

## 2. Pruebas

| CP | Cambio |
|---|---|
| CP-74 | Verifica además que se devuelva el producto. La precondición pasa a describir solo el estado del sistema. |
| CP-75 | Verifica que el error esté en `cant_stock` y que el stock siga en 0 en el objeto y en la base. |

---

## 3. Implementación (`apps/inventario/models.py`)

`ProductoFraccionado.aumentar_stock(cantidad)`:
1. Rechaza una cantidad vacía o no mayor a 0, con error en `cant_stock`.
2. Suma la cantidad y guarda. `save()` controla la precisión según la medición (entero por unidades, hasta 2 decimales por peso: D-20) y recalcula el estado.
3. Si la validación falla, recarga el objeto desde la base y vuelve a lanzar el error.
4. Devuelve el producto.

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_14](../pruebas/Pruebas_FRoja_Inventario_14.md)), con la operación vacía | CP-74 y CP-75 fallaron por su regla (`assert None is <ProductoFraccionado …>`, `DID NOT RAISE ValidationError`, stock sin sumar). Pasan 238 casos. |
| Fase verde 12 ([Pruebas_FVerde_Inventario_12](../pruebas/Pruebas_FVerde_Inventario_12.md)), con la implementación | **245 pasan**, 26 fallan, 7 omitidas. Solo cambiaron los 7 casos de CP-74 y CP-75. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

---

## 5. Problemas encontrados

Ninguno.

---

## 6. Próximo paso

`fraccionar()`, la operación nueva de D-69, con la carga de lotes al fraccionar acordada el 14/10/2026. También quedan pendientes, cada una en su paso: la reposición automática (D-70; CP-96 a CP-99), el aviso de carga de lotes por aumentos manuales (CP-103 a CP-105) y el campo del error de nombre repetido (CP-17, CP-28 y CP-30).
