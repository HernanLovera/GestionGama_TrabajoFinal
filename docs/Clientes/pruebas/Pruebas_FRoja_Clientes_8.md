# Pruebas — Fase roja 8 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la notificación de las promociones, los huecos de la mutación 7 |
| **Pruebas** | `apps/clientes/tests/test_notificacion_promociones.py`: las pruebas de CP-897 (un producto dado de baja) y CP-899 (un paso nuevo) |
| **Documento de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (CP-897 y CP-899) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_7.md](Pruebas_Mutacion_Clientes_7.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (07/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

- **CP-897:** Verano incluye también TOR003, dado de baja, que no tiene que aparecer en el correo.
- **CP-899:** el paso 3 notifica el plazo "Cemento" con la bolsa de cemento CEM001, un empaquetado medido por peso que se vende por bolsa: su precio va sin "el kg".

## 2. Ejecución

El sistema ya hace lo correcto, así que las pruebas ajustadas no pueden fallar en el proyecto (pasan las 2). La fase roja se hizo en copias, con los mutantes que habían sobrevivido aplicados:

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| C06 por kilo según la medición, sin mirar el tipo | CP-899, paso 3 | El precio de la bolsa aparece "el kg". |
| C08 incluye los productos dados de baja | CP-897 | El correo lista también TOR003. |

Cada prueba falla en la verificación nueva, por el cambio que introduce el mutante. Black acepta las pruebas sin cambios.
