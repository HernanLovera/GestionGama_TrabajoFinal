# Pruebas — Mutación 5 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | El nombre del item del catálogo, de hasta 100 caracteres (D-846): el modelo, la lectura del archivo y la migración |
| **Pruebas** | `apps/proveedores/tests/test_tablas.py`, `test_catalogo.py` y `test_vistas_catalogo.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_6.md](Pruebas_FVerde_Proveedores_6.md) |
| **Método** | 6 mutantes, en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**Primera corrida: 4 de 6 detectados.** Sobrevivieron N04 y N06. El autor aprobó agregar CP-1494 paso 2 (leer y guardar un nombre de exactamente 100 caracteres), y con él se detectan los dos: **6 de 6**.

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| N01 | El modelo admite 101 caracteres | `models.py` | CP-1432 |
| N02 | El modelo admite 99 caracteres | `models.py` | CP-1432 |
| N03 | La lectura admite 101 caracteres | `catalogo.py` | CP-1491 |
| N04 | La lectura rechaza 100 caracteres | `catalogo.py` | CP-1494 (con el paso 2) |
| N05 | El mensaje con el límite anterior (50) | `catalogo.py` | CP-1491 |
| N06 | La columna de la base sigue en 50 | `0002_nombre_del_item_del_catalogo.py` | CP-1494 (con el paso 2) |

## 2. Observaciones

- **N04:** ninguna prueba leía un nombre de exactamente 100 caracteres, así que el límite de la lectura no estaba probado.
- **N06:** CP-1432 paso 8 valida un nombre de 100, pero no lo guarda, y ningún otro caso guardaba un nombre de más de 50. Con la columna en 50, un catálogo con un nombre más largo fallaría al guardarse. CP-1494 paso 2 lo guarda.
- El código no cambió: solo se agregó la prueba.
