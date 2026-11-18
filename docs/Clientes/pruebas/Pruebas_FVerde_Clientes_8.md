# Pruebas — Fase verde 8 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la notificación de las promociones, los huecos de la mutación 7 |
| **Pruebas** | Todas las del proyecto; detalle de CP-897 y CP-899 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_8.md](Pruebas_FRoja_Clientes_8.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo se ajustaron CP-897 y CP-899 y sus pruebas, aprobados por el autor (07/11/2026). |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2197** |
| Pasaron (`.`) | **2191** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-897 (TOR003 dado de baja) | 1 | PASÓ |
| CP-899 (paso 3, el plazo "Cemento") | 1 | PASÓ |

**Interpretación.** El sistema ya hacía lo correcto, así que las pruebas ajustadas pasan sin cambios en el código. La cantidad es la misma de la fase verde 7: no se agregaron pruebas, se ampliaron dos. Las 6 omitidas son las mismas de las ejecuciones anteriores.
