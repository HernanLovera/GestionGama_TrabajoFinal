# Pruebas — Fase roja 32 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: cancelar una reserva (paso 10a), los huecos de la mutación 22 |
| **Pruebas** | `apps/ventas/tests/test_vistas_reservas.py` (CP-787 ajustado) y `apps/ventas/tests/test_vistas_cancelar_reserva.py` (CP-798 ajustado) |
| **Documentos de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (CP-787 y CP-798) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_22.md](Pruebas_Mutacion_Ventas_22.md) |
| **Cambios en el proyecto** | Solo los dos casos y sus pruebas, aprobados por el autor (06/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

A partir de los huecos de la mutación 22:
- **CP-787 y CP-798:** lo esperado dice que los productos se muestran en el orden en que se reservaron, y la prueba verifica que el tornillo aparezca antes que el cemento.
- **CP-787:** lo esperado dice que la ventana tiene la cruz, que la cierra sin pedir nada al servidor, y la prueba lo verifica como en CP-798.

## 2. Ejecución

El sistema ya hace lo correcto, así que las pruebas ajustadas no pueden fallar en el proyecto. La fase roja se hizo en una copia, con cada mutante que había sobrevivido aplicado de a uno. Se sumó V02 (&quot;Ver productos&quot; con los productos en otro orden), que no estaba en la mutación 22 y es el equivalente de W17 en esa ventana.

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| W17 la ventana de la cancelación con los productos en otro orden | CP-798 | En el orden: el cemento aparece antes que el tornillo. |
| V02 &quot;Ver productos&quot; con los productos en otro orden | CP-787 | En el orden, igual que W17. |
| V01 &quot;Ver productos&quot; sin el marco de la ventana | CP-787 | Falta la cruz. |
| P02 la cruz de &quot;Ver productos&quot; no cierra | CP-787 | La cruz no llama a `cerrarModal()`. |

Cada prueba falla en la verificación nueva, por el cambio que introduce su mutante.
