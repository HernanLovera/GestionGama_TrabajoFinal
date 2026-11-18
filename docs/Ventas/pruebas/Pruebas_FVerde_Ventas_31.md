# Pruebas — Fase verde 31 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con Mercado Pago (paso 10d), después de la mutación 30 |
| **Pruebas** | Todas las del proyecto; detalle de los casos agregados (CP-1008 a CP-1011) y de los ajustados (CP-1001, CP-1002, CP-1004, CP-1005, CP-1006) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_31.md](Pruebas_Mutacion_Ventas_31.md) (la fase roja de las pruebas agregadas: cada una falla con su mutante) |
| **Cambio previo a esta ejecución** | Ninguno en el código: solo las pruebas que cierran los huecos de la mutación 30 y su documentación, aprobadas por el autor (08/11/2026). |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2331** |
| Pasaron (`.`) | **2325** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

`check` y `makemigrations --check`: sin problemas. Cobertura de `apps/ventas/views/reservas.py` y `apps/ventas/views/cobro.py`: 100 %.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1008 y CP-1010 | 2 | PASARON |
| CP-1009 | 2 | PASARON |
| CP-1011 | 1 | PASÓ |
| CP-1001, CP-1002, CP-1004, CP-1005 y CP-1006 (con los pasos agregados) | 5 | PASARON |
