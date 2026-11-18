# Pruebas — Fase verde 4 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la lista con la búsqueda, los huecos de la mutación 3 |
| **Pruebas** | Todas las del proyecto; detalle de CP-856 y CP-860 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_4.md](Pruebas_FRoja_Clientes_4.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo las pruebas ajustadas de la fase roja 4. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2139** |
| Pasaron (`.`) | **2133** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-856 (con el paso 2) | 2 | PASARON |
| CP-860 (con el contador) | 1 | PASÓ |

**Interpretación.** El sistema ya hacía lo que piden los casos; la fase roja 4 mostró que las pruebas detectan los mutantes que antes sobrevivían. Antes eran 2132; se suma el paso 2 de CP-856 (la verificación del contador está dentro de la prueba de CP-860). Las 6 omitidas son las mismas de las ejecuciones anteriores.
