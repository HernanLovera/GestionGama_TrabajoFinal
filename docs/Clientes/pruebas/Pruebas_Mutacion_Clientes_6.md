# Pruebas — Mutación 6 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el alta, la modificación y la baja (D-441 a D-453), después de cerrar el hueco de la mutación 5 |
| **Código mutado** | El mismo de [Pruebas_Mutacion_Clientes_5.md](Pruebas_Mutacion_Clientes_5.md) |
| **Pruebas** | Todas las de `apps/clientes/tests`, con CP-871 y CP-880 ajustados |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_6.md](Pruebas_FVerde_Clientes_6.md) |
| **Método** | El de la mutación 5, con los mismos 29 mutantes. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **29** |
| Detectados | **28** |
| Sobreviven | **1** (equivalente) |

Los mismos resultados de la mutación 5, salvo F01 (el dato obligatorio con el mensaje de Django), que ahora detecta CP-871.

## 2. El mutante que sobrevive

| Mutante | Análisis |
|---|---|
| F02 el DNI repetido también con el mensaje de Django | **Equivalente**, como en la mutación 5: Django no controla la unicidad de un dato que ya tiene un error, y el DNI repetido ya tiene el error del modelo. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m6/`).
