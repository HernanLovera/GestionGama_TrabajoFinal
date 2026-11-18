# Pruebas: verificación por mutación, Ventas, ejecución 14

| | |
|---|---|
| **Fecha** | 29/10/2026 |
| **Módulo** | Gestión de ventas: el cobro con Mercado Pago con la pasarela simulada (paso 8), con sus puntos de contacto en inventario y descuentos |
| **Pruebas** | `apps/ventas/tests/test_orden_pago.py`, `test_vistas_cobro.py`, `test_vistas_registro.py` y `test_registro.py`; en inventario, `TestCobrosPendientes`, `TestBajaYOrdenSimultaneas` y `TestStockDeLasOrdenesVencidas`; en descuentos, `TestDevolverUnidadesALotes` y `TestCargaDeLotesConOrdenesVencidas` |
| **Fase verde** | [Pruebas_FVerde_Ventas_14.md](Pruebas_FVerde_Ventas_14.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre copias. |

---

## 1. Método

Cada mutación cambia una parte del código del paso 8 en una copia del proyecto. Después se corren las pruebas hasta la primera falla y se restaura el archivo. Una mutación queda **detectada** si alguna prueba falla.

Las 105 mutaciones se repartieron en tres copias, cada una con su propia base de pruebas y sus propias bases de Redis. Al terminar, las tres copias quedaron iguales al proyecto.

## 2. Resultado

| Grupo | Mutaciones | Detectadas | Sobreviven |
|---|---|---|---|
| O01 a O37: la orden de pago y la tarea | 37 | 34 | O06, O19, O22 |
| S01 a S03: los servicios para inventario y descuentos | 3 | 3 | — |
| P01 a P03: la firma | 3 | 3 | — |
| W01 a W33: las vistas del cobro y el webhook | 33 | 33 | — |
| R01 a R07: la confirmación y la vuelta a la carga | 7 | 6 | R04 |
| T01 a T10: las plantillas | 10 | 6 | T04, T06, T08, T09 |
| I01 a I07: inventario | 7 | 7 | — |
| D01 a D05: descuentos | 5 | 5 | — |
| **Total** | **105** | **97** | **8** |

## 3. Las que sobreviven

| Mutación | Cambio | Por qué sobrevive | Clasificación |
|---|---|---|---|
| O22 | `terminar` guarda el producto con el ajuste de lotes | Cuando el stock aumenta, `save()` no toca los lotes. Como `terminar` solo suma stock, hace lo mismo con el ajuste o sin él. | **Equivalente** |
| O06 | Crear una orden con el comentario vacío lo guarda vacío y no nulo | D-366 dice que el comentario vacío de la orden se guarda nulo, pero ninguna prueba crea una orden sin comentario. | **Hueco**: falta un caso |
| O19 | `terminar` no bloquea los productos | Sin el bloqueo, una venta simultánea del mismo producto se pierde: `terminar` guarda el stock que leyó antes de esa venta. D-373 no prueba una cancelación ni un vencimiento simultáneos con una venta. | **Hueco**: falta un caso |
| R04 | La ventana del cobro muestra el descuento en 0 | CP-742 no menciona el subtotal ni el descuento de la ventana, solo el total. | **Hueco**: el resultado esperado de CP-742 está incompleto |
| T04 | La consulta del estado no envía la clave de la orden | CP-742 lo pide, pero la prueba busca la clave en toda la página, y la clave también está en los botones. | **Hueco**: la prueba es más débil que el caso |
| T06 | El recuadro del QR no muestra el total | CP-742 lo pide, pero la prueba cuenta "$ 358,40" en toda la página, y ya aparece en el renglón y en el total. | **Hueco**: la prueba es más débil que el caso |
| T08 | "Simular pago aprobado" envía "rechazado" | Ninguna prueba mira qué envía cada botón: las pruebas llaman a la vista directamente. | **Hueco**: el resultado esperado de CP-742 está incompleto |
| T09 | "Cancelar el cobro" no envía la clave de la orden | Lo mismo que T08. | **Hueco**: el resultado esperado de CP-742 está incompleto |

**97 de 105 detectadas.** Una es equivalente y las otras siete muestran huecos de las pruebas. Las correcciones se proponen al autor antes de escribirlas.
