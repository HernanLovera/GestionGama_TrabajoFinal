# Pruebas — Mutación 9 — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Alcance** | El nombre del item del catálogo, de hasta 300 caracteres (D-869): el modelo, la lectura del archivo y la migración |
| **Pruebas** | `apps/proveedores/tests/test_tablas.py` y `test_catalogo.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_10.md](Pruebas_FVerde_Proveedores_10.md) |
| **Método** | 6 mutantes, en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**6 de 6 detectados.**

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| N01 | El modelo admite 301 caracteres | `models.py` | CP-1432 |
| N02 | El modelo admite 299 caracteres | `models.py` | CP-1432 |
| N03 | La lectura admite 301 caracteres | `catalogo.py` | CP-1491 |
| N04 | La lectura rechaza 300 caracteres | `catalogo.py` | CP-1494 |
| N05 | El mensaje con el límite anterior (100) | `catalogo.py` | CP-1491 |
| N06 | La columna de la base sigue en 100 | `0003_nombre_del_item_de_300.py` | CP-1494 |

## 2. Observaciones

- Son los mismos mutantes de la [mutación 5](Pruebas_Mutacion_Proveedores_5.md) (D-846), con el límite nuevo: los casos que se agregaron entonces (CP-1494 paso 2) siguen detectando el límite de la lectura y la columna de la base.
- No hubo que cambiar ninguna prueba.
