# Pruebas — Fase roja 43 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de inventario: lo enviado se controla con formularios, los huecos de la mutación 25 |
| **Pruebas** | `test_vistas_inventario.py`: la prueba de CP-167 (un paso nuevo) y la del paso 5 de CP-824 (con la categoría) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (CP-167 y CP-824) |
| **Ejecución anterior** | [Pruebas_Mutacion_Inventario_25.md](Pruebas_Mutacion_Inventario_25.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (07/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

- **CP-167:** el paso 5 busca &quot;  martillo  &quot; (con espacios en los extremos) y espera MAR001.
- **CP-824, paso 5:** la lista se pide también con la categoría Fijaciones, y el enlace a la página 2 tiene que llevarla.

## 2. Ejecución

El sistema ya hace lo correcto, así que las pruebas ajustadas no pueden fallar en el proyecto (pasan las 6 ejecuciones). La fase roja se hizo en copias, con los mutantes que habían sobrevivido aplicados:

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| F02 la búsqueda conserva los espacios | CP-167, paso 5 | No encuentra ningún producto. |
| I02 los enlaces pierden las categorías | CP-824, paso 5 | El enlace a la página 2 no lleva la categoría. |
| P06 &quot;Cancelar&quot; de la modificación con los objetos validados | — | Sobrevive, como se esperaba: es equivalente. |

Cada prueba falla en la verificación nueva, por el cambio que introduce el mutante. Black acepta las pruebas sin cambios.
