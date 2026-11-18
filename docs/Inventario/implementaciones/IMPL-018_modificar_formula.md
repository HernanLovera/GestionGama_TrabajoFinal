# IMPL-018: `FormulaCalculo.modificar()` y `recalcular_precios()`

| | |
|---|---|
| **Fecha** | 12/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (casos ampliados y nuevos) e implementación de dos operaciones del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (12/10/2026) |
| **Decisiones** | D-19, D-29, D-45, D-59, D-60, D-65 (nueva), D-66 (nueva) |
| **Pruebas** | CP-10 y CP-11 (ampliados), CP-12, CP-13, CP-116 y CP-117 (nuevos). Se destrabaron CP-36, CP-114 y CP-115 |
| **Documentación** | CU-23, CU-24, CO-26, CO-27, DSD CO-26, DSD CO-27, RF-06 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Alcance | `modificar()` y `recalcular_precios()` en el mismo paso, porque `modificar()` recalcula los precios (CP-12). `aplicar()` queda para otro paso. |
| Qué devuelve `modificar()` | La fórmula, como indica el DSD de CO-26. |
| Contraseña del gerente | La verifica `:Sistema` antes de llamar a `modificar()` (D-45). Fuera de este paso. |
| Precio de venta que superaría el máximo con la fórmula nueva | La fórmula no se aplica. Se informa con un **error general** que nombra el producto, y no cambian ni la fórmula ni los precios (**D-65**). Caso nuevo **CP-116**. |
| Productos dados de baja | El recálculo los omite (**D-66**). Caso nuevo **CP-117**. |
| Decimales en IVA y ganancia | El control de D-60 se aplica también en `FormulaCalculo.save()`. |
| `recalcular_precios()` | No devuelve nada (la versión vieja devolvía cantidades que no figuran en la documentación). |
| Documentación del TF | En §8: el DSD de CO-27 debe mostrar el recálculo de precios, y CU-23 debe aclarar D-65 y D-66. |

---

## 2. Pruebas

| CP | Cambio |
|---|---|
| CP-10 | Verifica además que `modificar()` devuelva la fórmula. |
| CP-11 | Verifica que, después de un rechazo, la fórmula siga en 21/103 en el objeto y en la base. |
| CP-116 | **Nuevo** (sección 2). Con un producto de precio de compra 99.999.999,99: con factor 100 la fórmula se aplica (precio de venta 9.999.999.999,00); con factor 100,01 se rechaza con un error general que nombra a TOR001, sin cambios. |
| CP-117 | **Nuevo** (sección 2). Con TOR001 dado de baja y CLV001 activo: al cambiar la fórmula, TOR001 conserva 2240,00 y CLV001 y su fraccionado se recalculan. |

---

## 3. Implementación (`apps/inventario/models.py`)

| Método | Detalle |
|---|---|
| `FormulaCalculo.save()` | Antes de validar, rechaza decimales en `iva` y `ganancia` (D-60). |
| `FormulaCalculo.modificar(iva, ganancia)` | Asigna los parámetros y, en una transacción, guarda la fórmula y llama a `recalcular_precios()`. Si algo falla, recarga el objeto desde la base y vuelve a lanzar el error. Devuelve la fórmula. |
| `FormulaCalculo.recalcular_precios()` | Guarda cada empaquetado activo con precio de compra mayor a 0. Su `save()` calcula el precio con la fórmula vigente, ya guardada, y actualiza el fraccionado. Si un producto superaría el precio máximo, lanza un error general que lo nombra. Todo ocurre en una transacción. |
| `recalcular_todos_los_precios()` | Eliminado. |

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_9](../pruebas/Pruebas_FRoja_Inventario_9.md)), con las operaciones vacías | CP-10 a CP-13, CP-114 a CP-117 fallaron por su regla (`assert None is <FormulaCalculo …>`, `DID NOT RAISE`, precios sin recalcular). CP-36 pasó trivialmente: si la fórmula no cambia, el precio 0 se mantiene. |
| Fase verde 7 ([Pruebas_FVerde_Inventario_7](../pruebas/Pruebas_FVerde_Inventario_7.md)), con la implementación | **223 pasan** (antes 203), 45 fallan, 7 omitidas. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

---

## 5. Problemas encontrados

Ninguno en la implementación.

**Observación:** CP-36 pasa con la operación vacía, así que en esta fase roja no se lo vio fallar por su regla. Con la implementación, su verificación es real: la fórmula cambia y el producto con precio 0 queda en 0.

---

## 6. Pendientes

- `apps/inventario/admin.py` (línea 259) y `apps/inventario/views/formula.py` (línea 137) llaman a `recalcular_todos_los_precios()`, que ya no existe, y usan las cantidades que devolvía. Se adaptarán con la vista y el admin. La vista además verificará la contraseña (D-45) y mostrará los mensajes del DSD.
- `aplicar()` (CP-08, CP-09): hoy el cálculo se llama `calcular_precio_venta(precio_compra)` en `FormulaCalculo`.

---

## 7. Próximo paso

Siguiente operación del método a, a definir por el autor.
