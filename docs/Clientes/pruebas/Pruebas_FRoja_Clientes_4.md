# Pruebas — Fase roja 4 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la lista con la búsqueda, los huecos de la mutación 3 |
| **Pruebas** | `apps/clientes/tests/test_vistas_clientes.py`: las pruebas de CP-856 (un paso nuevo) y de CP-860 (una verificación nueva) |
| **Documento de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (CP-856 y CP-860) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_3.md](Pruebas_Mutacion_Clientes_3.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (07/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

- **CP-856:** el paso 2 pide la pantalla completa con la búsqueda &quot;laura&quot;: el encabezado tiene que decir &quot;1 cliente&quot;.
- **CP-860:** al buscar, la respuesta trae el contador del encabezado (&quot;1 cliente&quot;), marcado para reemplazar al de la pantalla.

## 2. Ejecución

El sistema ya hace lo correcto, así que las pruebas ajustadas no pueden fallar en el proyecto (pasan las 29 de la lista). La fase roja se hizo en copias, con los mutantes que habían sobrevivido aplicados:

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| P01 el total de la pantalla sin singular | CP-856, paso 2 | El encabezado dice &quot;1 clientes&quot;. |
| R02 al buscar no se actualiza el contador | CP-860, paso 2 | La respuesta no trae el contador del encabezado. |

Cada prueba falla en la verificación nueva, por el cambio que introduce el mutante. Black (el del hook del proyecto) reacomodó la búsqueda del contador en varias líneas.
