# Pruebas — Mutación 22 — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: cancelar una reserva (paso 10a, D-405 a D-409) |
| **Código mutado** | `apps/ventas/models.py` (`Reserva.cancelar`), `apps/usuarios/servicios.py` (el permiso), `apps/ventas/views/reservas.py`, `apps/ventas/views/ventas.py` (`PLANTILLA_PRODUCTOS_RESERVA`), `apps/ventas/urls.py`, `ventas.html` (los mensajes de la pestaña de reservas), `_tabla_reservas.html`, `_modal_cancelar_reserva.html` y `_modal_productos_reserva.html` |
| **Pruebas** | `apps/ventas/tests/test_reservas.py`, `test_vistas_cancelar_reserva.py` y `test_vistas_reservas.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_22.md](Pruebas_FVerde_Ventas_22.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **46** |
| Detectados | **41** |
| Sobreviven | **5** |

| Grupo | Mutantes | Detectados |
|---|---|---|
| El modelo: `cancelar` (C01 a C10) | 10 | 8 |
| El permiso (S01) | 1 | 1 |
| Las vistas de la cancelación (W01 a W17) | 17 | 16 |
| Las direcciones (U01, U02) | 2 | 2 |
| La ventana &quot;Ver productos&quot; (V01, P01, P02) | 3 | 1 |
| El botón de la lista (T01 a T04) | 4 | 4 |
| La ventana de la cancelación (K01 a K08) | 8 | 8 |
| Los mensajes en la pestaña de reservas (H01) | 1 | 1 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| C06 el rechazo no vuelve a leer la reserva | Si la cancelación se rechaza, la reserva no se vuelve a leer de la base. | **Equivalente.** `cancelar` ya la volvió a leer al bloquearla, antes de controlar el estado: cuando se rechaza, la reserva en memoria ya es la de la base. La segunda lectura queda como resguardo, igual que en `Venta.anular`. |
| C07 guarda la reserva entera | Se guardan todos los datos de la reserva, no solo el estado. | **Equivalente.** La reserva se acaba de leer de la base con el bloqueo puesto: los demás datos son los mismos que ya están guardados. Guardar solo el estado lo deja explícito. |
| W17 la ventana con los productos en otro orden | La ventana de la cancelación muestra los productos del último al primero. | **Hueco.** CP-798 los enumera en el orden en que se reservaron, pero la prueba verifica cada renglón por separado, sin mirar el orden. Lo mismo pasa con &quot;Ver productos&quot; (CP-787). |
| V01 Ver productos sin el marco de la ventana | &quot;Ver productos&quot; usa otra vez `_detalle_reserva.html`, que ahora solo tiene las columnas: se muestran sin el fondo, la caja ni la cruz. | **Hueco.** CP-787 solo verifica los datos, no que la ventana tenga la cruz para cerrarla. Justamente es lo que podía romper la división de la plantilla. |
| P02 Ver productos sin la cruz | La cruz de &quot;Ver productos&quot; no cierra la ventana. | **Hueco.** El mismo de V01. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/paso10a/m22/mut_a.log`, `mut_b.log` y `mut_c.log`).

## 3. Propuesta para cerrar los huecos

Aprobada por el autor (06/11/2026); ver [Pruebas_FRoja_Ventas_32.md](Pruebas_FRoja_Ventas_32.md):
- **CP-787 y CP-798:** que lo esperado diga que los productos se muestran en el orden en que se reservaron, y que la prueba verifique el orden.
- **CP-787:** que lo esperado diga que la ventana tiene la cruz, que la cierra sin pedir nada al servidor, como ya dice CP-798. Que la prueba lo verifique como en CP-798.
