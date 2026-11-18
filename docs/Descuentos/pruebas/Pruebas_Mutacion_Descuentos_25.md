# Pruebas — Mutación 25 — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes por fecha (D-410 a D-412), después de cerrar el hueco de la mutación 24 |
| **Código mutado** | El mismo de [Pruebas_Mutacion_Descuentos_24.md](Pruebas_Mutacion_Descuentos_24.md) |
| **Pruebas** | Todas las de `apps/descuentos/tests`, con CP-805 ajustado |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_26.md](Pruebas_FRoja_Descuentos_26.md) |
| **Método** | El de la mutación 24, con los mismos 14 mutantes. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **14** |
| Detectados | **13** |
| Sobreviven | **1** (equivalente) |

Los mismos resultados de la mutación 24, salvo L12 (la carga devuelve solo los lotes recibidos), que ahora detecta CP-805.

## 2. El mutante que sobrevive

| Mutante | Análisis |
|---|---|
| L11 aplica los cambios antes de controlar el total | **Equivalente**, como en la mutación 24: todo ocurre dentro de la transacción de la carga, y el rechazo la deshace sin dejar ningún cambio. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/lotes/m25/`).
