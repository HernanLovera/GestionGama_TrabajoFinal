# Pruebas — Mutación 2 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el modelo (D-422 a D-433), después de cerrar los huecos de la mutación 1 |
| **Código mutado** | El mismo de [Pruebas_Mutacion_Clientes_1.md](Pruebas_Mutacion_Clientes_1.md) |
| **Pruebas** | Todas las de `apps/clientes/tests`, con CP-828 y CP-841 ajustados |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_2.md](Pruebas_FVerde_Clientes_2.md) |
| **Método** | El de la mutación 1, con los mismos 32 mutantes. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **32** |
| Detectados | **31** |
| Sobreviven | **1** (equivalente) |

Los mismos resultados de la mutación 1, salvo los dos huecos, que ahora se detectan:

| Mutante | Prueba que lo detecta |
|---|---|
| R02 el nombre sin la ü | CP-828 (paso 4) |
| A08 un rechazo de la modificación deja los datos en memoria | CP-841 |

## 2. El mutante que sobrevive

| Mutante | Análisis |
|---|---|
| U05 el alta valida también la unicidad de Django | **Equivalente**, como en la mutación 1: Django no controla la unicidad de un dato que ya tiene un error, y el DNI repetido ya tiene el error del modelo. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m2/`).
