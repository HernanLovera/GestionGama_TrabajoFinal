# Pruebas — Fase roja 6 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el alta, la modificación y la baja, el hueco de la mutación 5 |
| **Pruebas** | `apps/clientes/tests/test_vistas_abm.py`: las pruebas de CP-871 y CP-880 |
| **Documento de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (CP-871 y CP-880) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_5.md](Pruebas_Mutacion_Clientes_5.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (07/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

CP-871 (el alta) y CP-880 (la modificación) verifican, además del dato con el error, el mensaje de cada caso: el del modelo (por ejemplo, El nombre es obligatorio.), como ya decían sus resultados esperados. Lo esperado de los dos casos lista ahora cada mensaje.

## 2. Ejecución

El sistema ya hace lo correcto, así que las pruebas ajustadas no pueden fallar en el proyecto (pasan las 10). La fase roja se hizo en copias, con los mutantes que habían sobrevivido aplicados:

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| F01 el dato obligatorio con el mensaje de Django | CP-871 (los nombres vacíos) | El mensaje es Este campo es obligatorio. y no El nombre es obligatorio. |
| F02 el DNI repetido también con el mensaje de Django | — | Sobrevive, como se esperaba: es equivalente. |

La prueba falla en la verificación nueva, por el cambio que introduce el mutante. Black (el del hook del proyecto) reacomodó la lista de casos.
