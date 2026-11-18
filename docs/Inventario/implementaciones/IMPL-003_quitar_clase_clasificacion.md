# IMPL-003 — Eliminación de la clase abstracta `Clasificacion`

| | |
|---|---|
| **Fecha** | 04/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Corrección de IMPL-002 (solo código, sin cambios en la base de datos) |
| **Solicitado por** | Autor del proyecto (04/10/2026) |
| **Antecedente** | [IMPL-002](IMPL-002_modelo_inventario.md) |

---

## 1. Motivo

En IMPL-002 se agregaron a `apps/inventario/models.py` tres elementos que **no figuran en la documentación del proyecto** y que no se consultaron con el autor como decisiones aparte:

| Elemento | Qué era |
|---|---|
| `Clasificacion` | Clase abstracta (sin tabla) con el código común de categoría, marca, modelo y tamaño |
| `unico_entre_activos()` | Función auxiliar que armaba la restricción de nombre único |
| `campo_en_producto` | Atributo de clase usado por `productos_asignados()` |

Aunque `Clasificacion` era abstracta y Django no creaba ninguna tabla para ella, el autor pidió quitarla para que el código respete el modelo relacional, donde no existe.

---

## 2. Qué se hizo

En `apps/inventario/models.py`:

- Se eliminaron `Clasificacion`, `unico_entre_activos()` y `campo_en_producto`.
- `CategoriaProducto`, `MarcaProducto`, `ModeloProducto` y `TamanoProducto` vuelven a heredar directamente de `models.Model`. Cada una define sus propios `nombre`, `baja`, `Meta` (con su restricción de unicidad), `__str__`, `save()` y `productos_asignados()`.

**El comportamiento y la estructura de la base de datos no cambian:** mismos campos, mismos nombres de restricciones y mismas reglas.

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Tablas de inventario en la base | Las mismas 8 tablas; no existe ni existió tabla `clasificacion` |
| `makemigrations inventario --check` | Sin cambios (no requiere migración) |
| `ruff check apps/inventario/models.py` | Sin observaciones |
| `pytest --create-db` | **183 aprobadas** |
| Cobertura de `models.py` | 97 % (antes 98 %): ahora hay cuatro métodos `__str__` separados en lugar de uno compartido; siguen sin cubrir porque son solo de presentación |

---

## 4. Problemas encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | Al reescribir las clases quedaron líneas en blanco de más y faltó separación antes de `MarcaProducto`. | Corregido; `ruff` sin observaciones. |

---

## 5. Lección aplicada al proceso

Desde ahora, cualquier elemento de código que no surja directamente de la documentación (clases auxiliares, funciones de ayuda, métodos o atributos nuevos) se consulta con el autor como **decisión separada** antes de incluirlo en una propuesta.
