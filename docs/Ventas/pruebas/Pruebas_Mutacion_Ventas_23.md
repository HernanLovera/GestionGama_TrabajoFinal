# Pruebas — Mutación 23 — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: cancelar una reserva (paso 10a, D-405 a D-409), después de cerrar los huecos de la mutación 22 |
| **Código mutado** | El mismo de [Pruebas_Mutacion_Ventas_22.md](Pruebas_Mutacion_Ventas_22.md) |
| **Pruebas** | `apps/ventas/tests/test_reservas.py`, `test_vistas_cancelar_reserva.py` y `test_vistas_reservas.py`, con CP-787 y CP-798 ajustados |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_32.md](Pruebas_FRoja_Ventas_32.md) |
| **Método** | El de la mutación 22, con un mutante más: V02 (&quot;Ver productos&quot; con los productos en otro orden). El programa ahora muestra también la línea donde falla cada prueba. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **47** |
| Detectados | **45** |
| Sobreviven | **2** (equivalentes) |

| Grupo | Mutantes | Detectados |
|---|---|---|
| El modelo: `cancelar` (C01 a C10) | 10 | 8 |
| El permiso (S01) | 1 | 1 |
| Las vistas de la cancelación (W01 a W17) | 17 | 17 |
| Las direcciones (U01, U02) | 2 | 2 |
| La ventana &quot;Ver productos&quot; (V01, V02, P01, P02) | 4 | 4 |
| El botón de la lista (T01 a T04) | 4 | 4 |
| La ventana de la cancelación (K01 a K08) | 8 | 8 |
| Los mensajes en la pestaña de reservas (H01) | 1 | 1 |

## 2. Los mutantes que sobreviven

| Mutante | Análisis |
|---|---|
| C06 el rechazo no vuelve a leer la reserva | **Equivalente**, como en la mutación 22: `cancelar` ya volvió a leer la reserva al bloquearla. |
| C07 guarda la reserva entera | **Equivalente**, como en la mutación 22: la reserva se acaba de leer con el bloqueo puesto. |

Los huecos de la mutación 22 (W17, V01 y P02) quedaron cerrados, y también V02.

**Una incidencia de la corrida.** Al imprimir la línea de la falla de C05, W09 y H01, el programa se detuvo por un carácter que la consola de Windows no puede mostrar. Cada mutante ya estaba restaurado (se verificó que las tres copias eran iguales al proyecto). Se corrigió la impresión y se corrieron de nuevo esos tres mutantes y los que faltaban. Los detalles están en `scratchpad/paso10a/m23/`.
