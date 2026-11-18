# IMPL-022: `unidades_al_fraccionar()` y `descontar_stock()`

| | |
|---|---|
| **Fecha** | 12/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (dos casos ajustados), decisiones de diseño e implementación de dos operaciones del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (12/10/2026) |
| **Decisiones** | D-37, D-41, D-47, D-48, D-53, D-64, D-69 (nueva), D-70 (nueva) |
| **Pruebas** | CP-70, CP-71, CP-72 (ajustado), CP-73 (ampliado) |
| **Documentación** | CU-25, CO-29, DSD CO-29, RF-03, RF-04 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Nuevo flujo de fraccionar | `:Sistema` → `ProductoEmpaquetado.fraccionar(cantidad)`. El empaquetado descuenta su stock (`descontar_stock()`, mensaje a sí mismo) y le aumenta el stock a su fraccionado (`aumentar_stock()`) (**D-69**). Así el "todo o nada" del fraccionamiento queda garantizado en el modelo. En §8 se registró el cambio al DSD de CO-29. |
| Qué devuelve `descontar_stock()` | Solo las unidades obtenidas. Con el flujo nuevo, es `fraccionar()` quien devuelve los dos productos a `:Sistema`. |
| Error de la cantidad | Con la etiqueta `cantidad_a_fraccionar` (nombre de CO-29 y del DSD), para que la pantalla lo muestre junto a ese campo. Mensajes del DSD. |
| Reposición automática | Es un proceso aparte, disparado por una **condición** (stock por debajo del umbral) y no por una operación en particular. Se inicia siempre que un empaquetado activo quede bajo su umbral, salvo en el alta, en la modificación del producto (no la inician) y en la modificación del umbral (se pregunta al usuario). El aviso se hace con la operación ya confirmada; si falla, la operación no se deshace (excepción a D-48). Las notificaciones las maneja proveedores (**D-70**). Se implementará en un paso propio; CP-96 a CP-99 se reescribirán allí. |
| Orden de trabajo | 1) `unidades_al_fraccionar()` y `descontar_stock()` (este paso); 2) `aumentar_stock()`; 3) `fraccionar()`; la reposición, en su propio paso. |

---

## 2. Pruebas

| CP | Cambio |
|---|---|
| CP-72 | Sin simulador de reposición, porque ya no es parte de esta operación. Verifica que devuelva 3500 unidades (35 × 100), además del stock 5 y el estado "Stock bajo". |
| CP-73 | Verifica que el error esté en `cantidad_a_fraccionar` y que el stock siga en 40 en el objeto y en la base. |
| CP-70, CP-71 | Sin cambios. |

En el documento de pruebas se registraron los casos, D-69 y D-70, y en §8 los cambios al DSD de CO-29 y a RF-03, CU-25 y CU-35 (D-48).

---

## 3. Implementación (`apps/inventario/models.py`)

| Método | Detalle |
|---|---|
| `ProductoEmpaquetado.unidades_al_fraccionar(cantidad)` | Rechaza si el producto no es fraccionable (error general). Si no, devuelve `cantidad × cant_paquete`. |
| `ProductoEmpaquetado.descontar_stock(cantidad)` | 1. Valida la cantidad (entera, de al menos 1 y no mayor al stock) antes de modificar nada. 2. Calcula las unidades. 3. Descuenta y guarda en una transacción; `save()` recalcula el estado. 4. Si la validación del guardado falla, recarga el objeto. 5. Devuelve las unidades. |

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_13](../pruebas/Pruebas_FRoja_Inventario_13.md)), con las operaciones vacías | CP-70 a CP-73 fallaron por su regla (`assert None == Decimal('200')`, `DID NOT RAISE ValidationError`). Pasan 231 casos. |
| Fase verde 11 ([Pruebas_FVerde_Inventario_11](../pruebas/Pruebas_FVerde_Inventario_11.md)), con la implementación | **238 pasan**, 33 fallan, 7 omitidas. Solo cambiaron los 7 casos de CP-70 a CP-73. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

---

## 5. Problemas encontrados

Ninguno en la implementación. Durante la planificación se replanteó la reposición automática: dejó de iniciarse desde el fraccionamiento y pasó a depender de la condición de stock (D-70). También se rediseñó el DSD de CO-29 (D-69).

---

## 6. Próximo paso

`aumentar_stock()`, con el aviso de carga de lotes a descuentos para los productos expirables (DEP-07b, CP-103 a CP-105), previa aprobación del autor.
