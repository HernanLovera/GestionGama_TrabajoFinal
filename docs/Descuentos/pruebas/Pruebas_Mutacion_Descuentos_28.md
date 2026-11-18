# Pruebas — Mutación 28 — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: el pedido de la notificación de las promociones (D-455) |
| **Código mutado** | `apps/descuentos/models.py` (los pedidos al dar de alta y activar un plazo, al cargar lotes y al modificar la anticipación, y la comparación de los lotes) y `apps/descuentos/tasks.py` (los pedidos de la tarea diaria) |
| **Pruebas** | Todas las de `apps/clientes/tests` y `apps/descuentos/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_28.md](Pruebas_FVerde_Descuentos_28.md) |
| **Corrida conjunta** | [Pruebas_Mutacion_Clientes_7.md](../../Clientes/pruebas/Pruebas_Mutacion_Clientes_7.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **11** |
| Detectados | **11** |
| Sobreviven | **0** |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| D01 el alta de un plazo no pide | Detectado | CP-890 |
| D02 activar pide aunque no se aplique hoy | Detectado | CP-891 |
| D03 activar no pide | Detectado | CP-891 |
| D04 solo los lotes nuevos, no las unidades de más | Detectado | CP-893 |
| D05 pide aunque no sumen unidades | Detectado | CP-895 |
| D06 la carga de lotes no pide | Detectado | CP-893 |
| D07 modificar la anticipación no pide | Detectado | CP-894 |
| D08 modificar compara con nada | Detectado | CP-894 |
| D09 la tarea diaria compara los lotes con el mismo día | Detectado | CP-895 |
| D10 la tarea diaria no pide por los plazos | Detectado | CP-892 |
| D11 la tarea diaria no pide por los lotes | Detectado | CP-895 |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m7/`).
