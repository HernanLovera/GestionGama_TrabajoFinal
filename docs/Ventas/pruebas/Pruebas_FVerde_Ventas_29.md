# Pruebas — Fase verde 29 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con efectivo (paso 10c), después de la mutación 28 |
| **Pruebas** | Todas las del proyecto; detalle de los casos agregados (CP-981 a CP-989) y de los ajustados (CP-965, CP-971, CP-974, CP-975, CP-979) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-514; CP-981 a CP-986 y CP-989) y [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-511 ajustada; CP-987 y CP-988) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_28.md](Pruebas_Mutacion_Ventas_28.md) |
| **Cambio previo a esta ejecución** | Las pruebas que cierran los huecos de la mutación 28 y, en el código, las dos líneas de "Volver" que no cambiaban nada (V11), quitadas por decisión del autor (verificado antes en una copia, aplicado con respaldo). |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2306** |
| Pasaron (`.`) | **2300** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Hooks de pre-commit, `check` y `makemigrations --check`: sin problemas. Cobertura de `apps/ventas/views/reservas.py`: 100 %.

CP-989 se agregó después de esta corrida (al revisar M04, sección 3) y se corrió con su archivo: `test_confirmar_reserva.py`, 17 pasan.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-981, CP-983 a CP-986 | 5 | PASARON |
| CP-982 | 2 | PASARON |
| CP-987 y CP-988 | 2 | PASARON |
| CP-989 | 1 | PASÓ |
| CP-965, CP-971, CP-974, CP-975 y CP-979 (ajustados) | 5 | PASARON |

## 3. Ajustes de las pruebas

- **CP-981, paso 2:** se esperaba el rechazo por el lote ("tiene 0"). Al cargar los lotes de nuevo sin el del 15/11, el modelo de descuentos revisa las reservas (D-497) y cancela en ese momento las que tenían items de ese lote: RVA-00000003 y también RVA-00000002. La confirmación las vuelve a leer después de bloquear y se rechaza con "La reserva ya está anulada.". El sistema hace lo correcto: se corrigió lo esperado.
- **CP-989, aprobado por el autor:** en el análisis de la mutación 28, M04 (el stock justo no alcanza) se había tomado por equivalente, por error: el razonamiento de los lotes vale solo para los productos con lotes. CP-989 confirma RVA-00000001 con TOR001 en 2.
