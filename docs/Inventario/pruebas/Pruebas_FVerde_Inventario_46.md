# Pruebas — Fase verde 46 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de inventario: las modificaciones del producto bloquean el producto, después de cerrar los huecos de la mutación 27 |
| **Pruebas** | Todas las del proyecto; detalle del paso 3 de CP-1024 y de CP-1025, y de CP-1031 |
| **Ejecución anterior** | [Pruebas_Mutacion_Inventario_28.md](Pruebas_Mutacion_Inventario_28.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo las pruebas agregadas por la mutación 27. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2360** |
| Pasaron (`.`) | **2354** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1024, paso 3 | 1 | PASÓ |
| CP-1025, paso 3 | 1 | PASÓ |
| CP-1031 | 1 | PASÓ |

**Interpretación.** El sistema ya hacía lo que piden los casos; la mutación 28 mostró que las pruebas detectan los mutantes que antes sobrevivían. Antes eran 2351; se suman las 3 pruebas agregadas. Todas las líneas que agregó la corrección quedan cubiertas por las pruebas. Las 6 omitidas son las mismas de las ejecuciones anteriores.
