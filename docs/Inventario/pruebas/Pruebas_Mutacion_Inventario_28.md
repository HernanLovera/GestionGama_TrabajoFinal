# Pruebas — Mutación 28 — Inventario

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de inventario: las modificaciones del producto bloquean el producto, después de cerrar los huecos de la mutación 27 |
| **Pruebas agregadas** | El paso 3 de CP-1024 y el de CP-1025, y CP-1031, nuevo (aprobados por el autor, 09/11/2026) |
| **Ejecución anterior** | [Pruebas_Mutacion_Inventario_27.md](Pruebas_Mutacion_Inventario_27.md) |
| **Método** | Los 5 mutantes que sobrevivían, en tres copias en paralelo, como en la mutación 27. Las pruebas agregadas no podían fallar en el proyecto, porque la implementación ya existía: su fase roja es esta corrida, en la que cada una falla con su mutante. |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| U01 umbral sin bloquear | Detectado | CP-1024, paso 3 |
| F01 fraccionado sin bloquear | Detectado | CP-1025, paso 3 |
| A06 el alta del empaquetado con las operaciones | Detectado | CP-1031, paso 1 |
| A07 el alta del fraccionado con la operación | Detectado | CP-1031, paso 2 |
| R02 la fórmula sin el orden de la clave | Sobrevive | — (no se puede probar de forma confiable; ver la mutación 27) |

Con esto se detectan 21 de los 22 mutantes. El que sobrevive no es un hueco de las pruebas: quedó explicado por decisión del autor.

Con el código del proyecto, las pruebas agregadas pasan (ver la fase verde 46).

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut2_d530_*.txt`).
