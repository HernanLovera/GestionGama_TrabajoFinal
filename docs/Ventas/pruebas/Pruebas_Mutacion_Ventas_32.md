# Pruebas — Mutación 32 — Ventas

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de ventas: el admin (paso 11), con el admin de clientes |
| **Código mutado** | `apps/ventas/admin.py` y `apps/clientes/admin.py` |
| **Pruebas** | `apps/ventas/tests/test_admin.py` (CP-1012 a CP-1014) y `apps/clientes/tests/test_admin.py` (CP-1015 a CP-1017) |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_32.md](Pruebas_FVerde_Ventas_32.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas del paso hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **41** |
| Detectados | **33** |
| Sobreviven | **8** (los 8, huecos) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| A01 se agregan ventas | Detectado | CP-1012 |
| A02 se agregan reservas | Detectado | CP-1012 |
| A03 se agrega historial | Detectado | CP-1012 |
| A04 se agregan órdenes | Detectado | CP-1012 |
| A05 se agregan items de la venta | Detectado | CP-1012 |
| A06 se agregan items de la reserva | Detectado | CP-1012 |
| A07 se modifican items de la venta | Detectado | CP-1012 |
| A08 se modifican items de la reserva | Detectado | CP-1012 |
| A09 se modifican ventas | Detectado | CP-1012 |
| A10 se modifican reservas | Detectado | CP-1012 |
| A11 se modifica el historial | Detectado | CP-1012 |
| A12 se modifican órdenes | Detectado | CP-1012 |
| A13 se borran items de la venta | Detectado | CP-1012 |
| A14 se borran items de la reserva | Detectado | CP-1012 |
| A15 se borran ventas | Detectado | CP-1012 |
| A16 se borran reservas | Detectado | CP-1012 |
| A17 se borra el historial | Detectado | CP-1012 |
| A18 se borran órdenes | Detectado | CP-1012 |
| A19 sin el filtro por estado de las ventas | Sobrevive | — |
| A20 sin el filtro por método | Sobrevive | — |
| A21 sin la búsqueda de ventas | Detectado | CP-1013 |
| A22 sin el filtro de las reservas | Sobrevive | — |
| A23 sin el filtro de las órdenes | Sobrevive | — |
| A24 sin la búsqueda de reservas | Detectado | CP-1013 |
| A25 la venta sin sus items | Detectado | CP-1012 |
| A26 la reserva sin sus items | Detectado | CP-1012 |
| C01 se agregan clientes | Detectado | CP-1015 |
| C02 se agregan enlaces | Detectado | CP-1015 |
| C03 se borran clientes | Detectado | CP-1015 |
| C04 se borran enlaces | Detectado | CP-1015 |
| C05 se modifican enlaces | Detectado | CP-1015 |
| C06 se modifica un cliente dado de baja | Detectado | CP-1016 |
| C07 se modifica el DNI | Detectado | CP-1016 |
| C08 se modifica la baja | Detectado | CP-1016 |
| C09 guarda sin la operación del modelo | Sobrevive | — |
| C10 la baja sin la operación | Detectado | CP-1017 |
| C11 otro mensaje de la baja | Detectado | CP-1017 |
| C12 el rechazo como aviso común | Detectado | CP-1017 |
| C13 sin la acción de la baja | Sobrevive | — |
| C14 sin la búsqueda de clientes | Sobrevive | — |
| C15 sin el filtro por la baja | Sobrevive | — |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| A19, A20, A22, A23 | Se quitan los filtros de las ventas (por estado y por método de pago), de las reservas y de las órdenes de pago. | **Hueco.** Django acepta filtrar por un campo del modelo desde la dirección aunque el filtro no esté en la página: CP-1013 filtraba así y no verificaba que la lista ofreciera el filtro. |
| C13 sin la acción de la baja | Se quita la acción &quot;Dar de baja los seleccionados&quot; de la lista. | **Hueco.** CP-1017 llamaba a la acción directamente, no desde la lista del admin. |
| C14 y C15, la búsqueda y el filtro de clientes | Se quitan la búsqueda por nombre, apellido y DNI y el filtro por la baja. | **Hueco.** D-528 los incluye, pero no tenían caso. |
| C09 guarda sin la operación del modelo | El admin guarda el cliente con el guardado común en lugar de `Cliente.modificar`. | **Hueco.** En el uso normal es igual. Pero si otro usuario da de baja al cliente mientras se lo modifica desde el admin, el guardado común escribe todos los datos leídos antes, también &quot;no dado de baja&quot;, y reactiva al cliente; `modificar` lo vuelve a leer, ve la baja y rechaza el cambio. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/primera11/`).
