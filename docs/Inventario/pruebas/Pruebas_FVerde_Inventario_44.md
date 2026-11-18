# Pruebas — Fase verde 44 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de inventario: lo enviado se controla con formularios, los huecos de la mutación 25 |
| **Pruebas** | Todas las del proyecto; detalle de CP-167 y CP-824 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_43.md](Pruebas_FRoja_Inventario_43.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo las pruebas ajustadas de la fase roja 43. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2041** |
| Pasaron (`.`) | **2035** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-167 (con el paso 5) | 5 | PASARON |
| CP-824, paso 5 (con la categoría) | 1 | PASÓ |

**Interpretación.** El sistema ya hacía lo que piden los casos; la fase roja 43 mostró que las pruebas detectan los mutantes que antes sobrevivían. Antes eran 2034; se suma el paso 5 de CP-167 (la verificación de la categoría está dentro de la prueba del paso 5 de CP-824). Las 6 omitidas son las mismas de las ejecuciones anteriores.
