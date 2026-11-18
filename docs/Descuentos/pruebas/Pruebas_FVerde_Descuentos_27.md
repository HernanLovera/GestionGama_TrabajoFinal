# Pruebas — Fase verde 27 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: lo enviado se controla con formularios, los huecos de la mutación 26 |
| **Pruebas** | Todas las del proyecto; detalle de CP-374, CP-486 y CP-816 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_28.md](Pruebas_FRoja_Descuentos_28.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo las pruebas nuevas y ajustadas de la fase roja 28. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2005** |
| Pasaron (`.`) | **1999** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-374 (con el paso 6) | 6 | PASARON |
| CP-486 (con la verificación nueva) | 1 | PASÓ |
| CP-816 | 4 | PASARON |

**Interpretación.** El sistema ya hacía lo que piden los casos; la fase roja 28 mostró que las pruebas detectan los mutantes que antes sobrevivían. Antes eran 1994; se suman 5 ejecuciones: el paso 6 de CP-374 y los 4 pasos de CP-816 (la verificación de CP-486 está dentro de su prueba). Las 6 omitidas son las mismas de las ejecuciones anteriores.
