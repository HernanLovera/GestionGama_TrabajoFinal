# Pruebas — Mutación 12 — Clientes

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de clientes: el DNI y el teléfono demasiado largos (corrección D-678) |
| **Pruebas** | `apps/clientes/tests/test_models.py` y `apps/clientes/tests/test_vistas_abm.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_13.md](Pruebas_FVerde_Clientes_13.md) |
| **Método** | 6 mutantes de `Cliente.clean_fields`, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**6 de 6 detectados.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| K01 | No descarta el error del tope | CP-1279 |
| K02 | Lo descarta solo en el teléfono | CP-1279 (el DNI) |
| K03 | Lo descarta solo en el DNI | CP-1279 (el teléfono) |
| K04 | Descarta el error del formato y deja el del tope | CP-827 (el DNI obligatorio) |
| K05 | Se pierden los errores de los datos | CP-827 |
| K06 | Descarta todos los errores del dato cuando falló el formato | CP-827 |

Un mutante que descartara el error del tope también cuando el formato está bien sería equivalente: un DNI o un teléfono con el formato correcto (hasta 8 y 15 dígitos) nunca supera el tope de la columna (15 y 20), así que no se incluyó.
