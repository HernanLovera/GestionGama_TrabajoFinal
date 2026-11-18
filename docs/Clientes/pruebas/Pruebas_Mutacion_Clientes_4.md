# Pruebas — Mutación 4 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la lista con la búsqueda (D-434 a D-440), después de cerrar los huecos de la mutación 3 |
| **Código mutado** | El mismo de [Pruebas_Mutacion_Clientes_3.md](Pruebas_Mutacion_Clientes_3.md) |
| **Pruebas** | Todas las de `apps/clientes/tests`, con CP-856 y CP-860 ajustados |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_4.md](Pruebas_FVerde_Clientes_4.md) |
| **Método** | El de la mutación 3, con los mismos 23 mutantes. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **23** |
| Detectados | **23** |
| Sobreviven | **0** |

Los mismos resultados de la mutación 3, y además se detectan los dos huecos:

| Mutante | Prueba que lo detecta |
|---|---|
| P01 el total de la pantalla sin singular | CP-856 (paso 2) |
| R02 al buscar no se actualiza el contador | CP-860 |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m4/`).
