# Pruebas — Fase roja 2 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el modelo, los huecos de la mutación 1 |
| **Pruebas** | `apps/clientes/tests/test_models.py`: las pruebas de CP-828 (un paso nuevo) y de CP-841 (una verificación nueva) |
| **Documento de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (CP-828 y CP-841) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_1.md](Pruebas_Mutacion_Clientes_1.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (07/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

- **CP-828:** el paso 4 registra un cliente con el nombre &quot;Güido&quot; y el apellido &quot;Ñúñez&quot;.
- **CP-841:** si la modificación se rechaza, el cliente con el que se pidió también conserva sus datos originales, sin volver a leerlo de la base.

## 2. Ejecución

El sistema ya hace lo correcto, así que las pruebas ajustadas no pueden fallar en el proyecto (pasan las 69 de clientes). La fase roja se hizo en copias, con los mutantes que habían sobrevivido aplicados:

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| R02 el nombre sin la ü | CP-828, paso 4 | &quot;Güido&quot; se rechaza. |
| A08 un rechazo de la modificación deja los datos en memoria | CP-841 | El cliente con el que se pidió la modificación queda con el nombre rechazado. |
| U05 el alta valida también la unicidad de Django | — | Sobrevive, como se esperaba: es equivalente. |

Cada prueba falla en la verificación nueva, por el cambio que introduce el mutante. Black acepta las pruebas sin cambios.
