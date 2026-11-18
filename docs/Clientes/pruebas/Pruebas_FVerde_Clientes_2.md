# Pruebas — Fase verde 2 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el modelo, los huecos de la mutación 1 |
| **Pruebas** | Todas las del proyecto; detalle de CP-828 y CP-841 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_2.md](Pruebas_FRoja_Clientes_2.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo las pruebas ajustadas de la fase roja 2. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2110** |
| Pasaron (`.`) | **2104** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-828 (con el paso 4) | 1 | PASÓ |
| CP-841 (con el cliente en memoria) | 5 | PASARON |

**Interpretación.** El sistema ya hacía lo que piden los casos; la fase roja 2 mostró que las pruebas detectan los mutantes que antes sobrevivían. La cantidad no cambia (2104): el paso nuevo de CP-828 y la verificación nueva de CP-841 están dentro de sus pruebas. Las 6 omitidas son las mismas de las ejecuciones anteriores.
