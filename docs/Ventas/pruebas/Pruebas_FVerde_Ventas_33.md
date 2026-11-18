# Pruebas — Fase verde 33 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de ventas: el admin (paso 11), con el admin de clientes, después de la mutación 32 |
| **Pruebas** | Todas las del proyecto; detalle de CP-1013 y CP-1017 (ajustados) y CP-1018 y CP-1019 (nuevos) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_33.md](Pruebas_Mutacion_Ventas_33.md) (la fase roja de las pruebas agregadas: cada una falla con su mutante) |
| **Corrida conjunta** | [Pruebas_FVerde_Clientes_11.md](../../Clientes/pruebas/Pruebas_FVerde_Clientes_11.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código: solo las pruebas que cierran los huecos de la mutación 32 y su documentación, aprobadas por el autor (09/11/2026). |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2339** |
| Pasaron (`.`) | **2333** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

`check` y `makemigrations --check`: sin problemas. Cobertura de los dos `admin.py`: 100 %.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1013 (ventas, con el paso agregado) | 1 | PASÓ |
| CP-1017 (clientes, la baja desde la lista del admin) | 1 | PASÓ |
| CP-1018 y CP-1019 (clientes) | 2 | PASARON |
