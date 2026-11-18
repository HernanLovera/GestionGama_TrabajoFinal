# IMPL-025: el nombre repetido se informa en el campo `nombre`

| | |
|---|---|
| **Fecha** | 14/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Corrección de la forma en que se informa un error de validación |
| **Aprobado por** | Autor del proyecto (14/10/2026) |
| **Decisiones** | D-02, D-16, D-23, D-37 |
| **Pruebas** | CP-17 (12 casos), CP-28, CP-30 (2 casos) |
| **Documentación** | CU-07, CU-09, CU-11, CU-13; CO-10, CO-14, CO-18, CO-22 |

---

## 1. El problema

Las pruebas esperan el error de nombre repetido en el campo `nombre` (D-37), y el modelo lo informaba como error general (`__all__`). La unicidad la controla una restricción de la base (`UniqueConstraint`) que tiene una **condición** (solo entre activos, D-16) y compara el nombre **en minúsculas** (`Lower("nombre")`). Django solo atribuye a un campo los errores de restricciones sobre campos simples y sin condición; en este caso los informa como error general. Se verificó en el código de Django del proyecto.

## 2. Alternativas evaluadas con el autor

| Opción | Resultado |
|---|---|
| **a) Extender `validate_constraints()` de Django en cada clasificación para pasar el error a `nombre`** | **Elegida.** La regla queda en un solo lugar (la restricción, que además protege la base, D-23). |
| b) Controlar el nombre repetido en `clean()` con una consulta propia | Descartada: duplica la regla, y el error saldría dos veces (`nombre` y `__all__`). |
| c) Aceptar el error general y cambiar las pruebas | Descartada: contradice D-37. |

## 3. Qué se hizo (`apps/inventario/models.py`)

`Categoria`, `Marca`, `Modelo` y `Tamano` extienden `validate_constraints()`: llaman al de Django y, si hay error, lo vuelven a informar en `nombre` con el mismo mensaje. Las únicas restricciones de estas clases son las del nombre (en `Categoria`, la de las raíces y la de las subcategorías de un mismo padre). El bloque se repite en las cuatro clases porque no tienen una clase común (decisión del autor, IMPL-003).

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja | Las pruebas ya fallaban por su regla en las ejecuciones anteriores (por ejemplo, la 27: `assert 'nombre' in {'__all__'}`). |
| Fase verde 14 ([Pruebas_FVerde_Inventario_14](../pruebas/Pruebas_FVerde_Inventario_14.md)) | **269 pasan** (antes 254), 11 fallan, 11 omitidas. Solo cambiaron los 15 casos de CP-17, CP-28 y CP-30. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

## 5. Problemas encontrados

Ninguno.

## 6. Próximo paso

A definir por el autor:
- la reposición automática (D-70; reescribir CP-96 a CP-99);
- el aviso de carga de lotes por aumentos manuales (replantear CP-103 a CP-105).
