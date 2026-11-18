# IMPL-048: adaptación del admin de inventario (paso 9)

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (admin de Django) |
| **Tipo de cambio** | Adaptación de una herramienta de desarrollo, sin pruebas propias (no está en la documentación del TF) |
| **Aprobado por** | Autor del proyecto (18/10/2026) |

---

## 1. Qué se resolvió

El admin de Django es una herramienta de respaldo para usar las funcionalidades sin depender de las pantallas durante el desarrollo. No tiene casos de uso ni contratos, así que no lleva un ciclo de TDD: se adaptó a lo implementado en los pasos anteriores, con la aprobación del autor, y se verificó con un recorrido en una copia.

## 2. Qué se cambió (`apps/inventario/admin.py`)

| Cambio | Motivo |
|---|---|
| La fórmula se guarda con `FormulaCalculo.modificar()`. | El admin llamaba a `recalcular_todos_los_precios()`, que ya no existe. Ahora registra la fórmula y recalcula todos los precios en una transacción; si algún precio superaría el máximo, no aplica nada e informa el error. |
| Acción "Dar de baja los seleccionados" (clasificaciones y empaquetados), con `dar_baja()`. | La baja pasa por los mismos controles que en las pantallas e informa lo que la impide. |
| Sin permiso de borrar productos ni clasificaciones; la casilla "baja" es de solo lectura. | Borrar o tildar la baja a mano saltearía los controles, el aviso a descuentos y la baja del fraccionado. |
| Columna y filtro "baja" en las clasificaciones. | Ver cuáles están dadas de baja. |
| Comentario actualizado (`sincronizar_con_origen`) y aclaración de que el fraccionado se da de alta aparte. | `sincronizar_con_paquete` ya no existe; el alta desde el admin no usa `crear()`. |

Limitación aceptada por el autor: si la fórmula no se aplica, Django muestra el error y también su mensaje genérico de modificación correcta.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Recorrido en una copia (superusuario, 13 casos: listas, altas y edición de los 7 modelos; fórmula que recalcula y que supera el máximo; acción de baja; marca en uso; sin borrado) | 13 pasan. No queda como prueba del proyecto. |
| `manage.py check` | Sin problemas. |
| `ruff check apps/inventario/admin.py` | Sin observaciones. |
| `pytest --create-db` (suite completa) | 696 pasan, 0 fallan, 15 omitidas. |

## 4. Próximo paso

Paso 10: adaptar `poblar_inventario`; después, vaciar el inventario de la base y volver a poblarlo.
