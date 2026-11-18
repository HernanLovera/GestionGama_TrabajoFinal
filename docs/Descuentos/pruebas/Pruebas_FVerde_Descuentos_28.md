# Pruebas — Fase verde 28 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: el pedido de la notificación de las promociones a los clientes (paso 4 del plan de clientes) |
| **Pruebas** | Todas las del proyecto; detalle de CP-890 a CP-895 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_29.md](Pruebas_FRoja_Descuentos_29.md) |
| **Corrida conjunta** | [Pruebas_FVerde_Clientes_7.md](../../Clientes/pruebas/Pruebas_FVerde_Clientes_7.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026): la función `pedir_notificacion` y los métodos `lotes_en_anticipacion` y `pedir_notificacion_si_suma` de `DescPorExpiracion` (con `aplica_en` usando `lotes_en_anticipacion`, para que la regla de la anticipación esté en un solo lugar); los pedidos al dar de alta y al activar un plazo, al cargar lotes, al modificar la anticipación y en la tarea diaria. |
| **Comando** | `pytest`, en dos partes |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Pasaron | **2191** |
| Fallaron | **0** |
| Omitidas | **6** |

`apps/descuentos/models.py` queda al 99 % (la línea sin ejecutar es el `__str__` de `Lote`, que ya existía) y `apps/descuentos/tasks.py` al 100 %.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-890 a CP-895 | 6 | PASARON |

**Interpretación.** Pasan las 6 pruebas que fallaban en la fase roja; el resto de las pruebas de descuentos sigue pasando con los pedidos agregados.
