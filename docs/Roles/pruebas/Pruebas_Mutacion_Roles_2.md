# Pruebas — Mutación 2 — Roles

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de roles: el modelo (paso 1 del plan, D-536), después de cerrar los huecos de la mutación 1 |
| **Pruebas agregadas** | CP-1066, CP-1067 y CP-1068, nuevos, y el paso 2 de CP-1052 (aprobados por el autor, 09/11/2026) |
| **Ejecución anterior** | [Pruebas_Mutacion_Roles_1.md](Pruebas_Mutacion_Roles_1.md) |
| **Método** | Los 5 mutantes que sobrevivían, en tres copias en paralelo, como en la mutación 1. Las pruebas agregadas no podían fallar en el proyecto, porque la implementación ya existía: su fase roja es esta corrida, en la que cada una falla con su mutante. |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| M07 la modificación no vuelve a validar cuando la base la rechaza | Detectado | CP-1066 |
| M08 la modificación guarda todos los datos del rol | Sobrevive | — (equivalente: ver la mutación 1) |
| B07 si la revocación falla, el rol en uso no se relee | Detectado | CP-1052, paso 2 |
| D02 no se elimina ningún rol | Detectado | CP-1067 |
| A05 el admin guarda sin la operación del modelo | Detectado | CP-1068 |

Con esto se detectan **50 de los 51 mutantes**. El que sobrevive no es un hueco de las pruebas: es equivalente, y quedó explicado por decisión del autor.

Con el código del proyecto, las pruebas agregadas pasan (ver la fase verde 2).

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut2_roles1_*.txt`).
