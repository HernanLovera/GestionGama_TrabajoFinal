# Pruebas — Fase roja 28 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: lo enviado se controla con formularios, los huecos de la mutación 26 |
| **Pruebas** | `TestFiltrosAlterados` (nueva, `test_vistas_descuentos.py`: CP-816), la prueba de CP-374 (`test_vistas_alta_plazo.py`, un paso nuevo) y la de CP-486 (`test_vistas_lotes.py`, una verificación nueva) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (D-414 ampliada, CP-374, CP-486 y CP-816) |
| **Ejecución anterior** | [Pruebas_Mutacion_Descuentos_26.md](Pruebas_Mutacion_Descuentos_26.md) |
| **Cambios en el proyecto** | Solo los casos, D-414 y las pruebas, aprobados por el autor (07/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

- **CP-374:** el paso 6 busca &quot;  tornillos  &quot; (con espacios en los extremos) y espera TOR001 y TOR002.
- **CP-486:** en el paso 1, la ventana no muestra ningún error (tampoco Faltan cargar 20 unidades.).
- **CP-816 (nuevo):** un filtro con un carácter nulo (la búsqueda, el estado o la pestaña) toma su valor por defecto, sin error y conservando los demás; con un estado desconocido, el enlace a la página 2 no lo lleva.
- **D-414:** dice qué pasa con un filtro que no se puede validar y que los enlaces de las páginas llevan solo los filtros validados.

## 2. Ejecución

El sistema ya hace lo correcto, así que las pruebas nuevas y ajustadas no pueden fallar en el proyecto (pasan las 11 ejecuciones). La fase roja se hizo en copias, con los mutantes que habían sobrevivido aplicados:

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| F04 sin los valores por defecto | CP-816, paso 1 | La pantalla da error (`KeyError: 'q'`): la búsqueda con el carácter nulo no tiene valor. |
| F05 los enlaces copian la dirección recibida | CP-816, paso 4 | El enlace a la página 2 lleva el estado &quot;activos&quot;. |
| B01 la búsqueda de productos conserva los espacios | CP-374, paso 6 | No sugiere ningún producto. |
| L03 aceptar la propuesta guarda aunque falte cargar | CP-486, paso 1 | La ventana muestra el error de lo que falta cargar. |
| L01 quitar acepta cualquier identificador | — | Sobrevive, como se esperaba: es equivalente. |

Cada prueba falla en la verificación nueva, por el cambio que introduce el mutante. Black acepta las pruebas (en la de CP-816 partió una línea larga).
