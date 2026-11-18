# Pruebas — Mutación 2 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el modelo del usuario y los permisos desde la base, después de cerrar los huecos de la mutación 1 |
| **Pruebas agregadas** | CP-1135, nuevo; el paso 3 de CP-1132; CP-1103 con espacios en todos los datos (aprobados por el autor, 10/11/2026) |
| **Corrección** | D-581: confirmar o rechazar una solicitud que un rechazo simultáneo borró informa La solicitud de registro ya no existe. (antes, un error del sistema) |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_1.md](Pruebas_Mutacion_Usuarios_1.md) |
| **Método** | Los 3 mutantes que sobrevivían y no son equivalentes, y 2 nuevos para la corrección, en tres copias en paralelo, como en la mutación 1. CP-1135 falló primero con el código anterior (fase roja: la segunda operación terminaba en `DoesNotExist`); los pasos agregados a CP-1103 y CP-1132 no podían fallar con el código del proyecto, porque ya lo hacía bien: su fase roja es esta corrida, en la que cada uno falla con su mutante. |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| O01 confirmar sin bloquear | Detectado | CP-1135 |
| O08 modificar sin quitar los espacios del teléfono | Detectado | CP-1103 |
| P03 el gerente sin controlar que esté activo | Detectado | CP-1132, paso 3 |
| Z01 confirmar sin controlar que la solicitud exista (nuevo) | Detectado | CP-1135 |
| Z02 rechazar sin controlar que la solicitud exista (nuevo) | Detectado | CP-1135 |
| E01 activo aunque esté dado de baja | Sobrevive | — (equivalente: ver la mutación 1) |

Con esto se detectan **58 de los 59 mutantes**. El que sobrevive no es un hueco de las pruebas: es equivalente, y quedó explicado por decisión del autor.

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut2_usr_*.txt`).
