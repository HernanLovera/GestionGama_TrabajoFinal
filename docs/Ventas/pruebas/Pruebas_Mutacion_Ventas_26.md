# Pruebas — Mutación 26 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: la cancelación automática de las reservas y el correo de la cancelación (paso 10b), con los descuentos aplicados en reservas pendientes |
| **Código mutado** | `apps/ventas/servicios.py`, `apps/ventas/models.py`, `apps/ventas/views/reservas.py`, `apps/clientes/servicios.py`, `apps/clientes/tasks.py`, `apps/descuentos/models.py`, `apps/descuentos/servicios.py`, `apps/descuentos/tasks.py`, las vistas de la baja de descuentos y `apps/inventario/models.py` |
| **Pruebas** | `apps/ventas/tests/test_cancelacion_automatica.py` y `apps/descuentos/tests/test_reservas_pendientes.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_26.md](Pruebas_FVerde_Ventas_26.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas del paso hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **28** |
| Detectados | **26** |
| Sobreviven | **2** (los dos, huecos) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| S01 el fin del plazo no cuenta | Detectado | CP-949 |
| S02 la anticipación no cuenta | Detectado | CP-951 |
| S03 el lote que ya no existe no cuenta | Detectado | CP-950 |
| S04 lo apartado por una orden no cuenta | Detectado | CP-953 |
| S05 lo apartado por órdenes que ya terminaron | Detectado | CP-953 |
| S06 no vuelve a leer el estado | Detectado | CP-960 |
| S07 no bloquea la reserva | Detectado | CP-960 |
| S08 otro detalle del anuncio | Detectado | CP-949 |
| S09 no pide el correo | Detectado | CP-955 |
| S10 el punto de contacto cuenta todas las reservas | Detectado | CP-961 |
| C01 la cancelación automática sin la razón | Detectado | CP-956 |
| C02 otro asunto | Detectado | CP-956 |
| C03 la falla no se avisa | Detectado | CP-948 |
| C04 el aviso no es solo para el gerente | Detectado | CP-957 |
| C05 el correo antes de confirmar | Detectado | CP-956 |
| R01 la cancelación a mano no envía el correo | Detectado | CP-958 |
| D01 modificar la expiración no revisa | Detectado | CP-951 |
| D02 cargar lotes no revisa | Detectado | CP-952 |
| D03 quitar los lotes vencidos no revisa | Sobrevive | — |
| D04 fraccionar no revisa | Detectado | CP-952 |
| D05 la tarea diaria no revisa al final | Detectado | CP-954 |
| I01 la venta de un empaquetado no revisa | Detectado | CP-950 |
| I02 la venta de un fraccionado no revisa | Sobrevive | — |
| A01 aprobar la orden no revisa | Detectado | CP-953 |
| M01 la baja no controla las reservas | Detectado | CP-961 |
| M02 desactivar no controla las reservas | Detectado | CP-961 |
| P01 el botón de la baja de un plazo pregunta igual | Detectado | CP-962 |
| P02 la baja de una expiración rechazada se muestra como falla | Detectado | CP-962 |

El mutante S08 se corrió dos veces: en la primera, el cambio rompía la sintaxis del archivo y las pruebas fallaban por eso; se corrigió para que solo cambie el texto del anuncio, y CP-949 lo detecta.

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| I02 la venta de un fraccionado no revisa | Una venta de un producto fraccionado que termina un lote no revisa las reservas. | **Hueco.** Ninguna prueba vende un fraccionado con una reserva de su lote (por ejemplo, cemento suelto reservado desde su promoción). |
| D03 quitar los lotes vencidos no revisa | Quitar los lotes vencidos no revisa las reservas. | **Hueco.** La tarea diaria revisa al final y cancela igual, así que en las pruebas no se nota. Pero si la tarea no corrió (por ejemplo, el servidor estaba apagado a las 00:00), los lotes vencidos los quita la venta siguiente al armarse, y ninguna prueba verifica que en ese caso se cancele la reserva. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m10b/`).
