# Pruebas — Fase verde 2 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de roles: el modelo (paso 1 del plan, D-536), después de cerrar los huecos de la mutación 1 |
| **Pruebas** | Todas las del proyecto; detalle de CP-1066, CP-1067, CP-1068 y el paso 2 de CP-1052 |
| **Ejecución anterior** | [Pruebas_Mutacion_Roles_2.md](Pruebas_Mutacion_Roles_2.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo las pruebas agregadas por la mutación 1. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2407** |
| Pasaron (`.`) | **2400** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1052, paso 2 | 1 (en la prueba de CP-1052) | PASÓ |
| CP-1066 | 1 | PASÓ |
| CP-1067 | 1 | PASÓ |
| CP-1068 | 1 | PASÓ |

**Interpretación.** El sistema ya hacía lo que piden los casos; la mutación 2 mostró que las pruebas detectan los mutantes que antes sobrevivían. Antes eran 2397; se suman las 3 pruebas nuevas. `apps/roles/models.py` queda con 98 % de cobertura: las dos líneas sin ejecutar vuelven a lanzar el error de la base si el alta o la modificación se rechazaran por otra causa que no sea el nombre repetido. Las 7 omitidas son las mismas de la fase verde 1.
