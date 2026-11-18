# Pruebas — Fase roja 9 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5 del plan) |
| **Pruebas** | `apps/clientes/tests/test_reserva_cliente.py` (CP-908 a CP-929) y `apps/clientes/tests/test_alta_reserva.py` (CP-930 a CP-934); los datos, en `apps/clientes/tests/conftest.py` |
| **Documentos de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (D-465 a D-478) y [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (D-479 a D-481) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_8.md](Pruebas_Mutacion_Clientes_8.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (08/11/2026). |

---

## 1. Ejecución

En el proyecto:

| Pruebas | Fallan | Pasan |
|---|---|---|
| `test_reserva_cliente.py` | 25 | 0 |
| `test_alta_reserva.py` | 9 | 0 |

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| La página del enlace (CP-908 a CP-929) | 25 | No existen las direcciones de la página (`clientes:reservar`, `confirmar_reserva`, `aplicar_reserva` y `cancelar_reserva`). |
| El alta de la reserva y las operaciones simultáneas (CP-930, CP-931, CP-933 y CP-934) | 5 | `EnlaceReserva` todavía no tiene `reservar`. |
| La fecha del lote en el item (CP-932) | 4 | `ItemReserva` todavía no tiene `fecha_expiracion_lote`. |

Todas fallan por lo que falta implementar.

Al escribir las pruebas se ajustaron los documentos (antes de esta ejecución):
- **Precondiciones:** las de CP-909, CP-914 y del cemento, porque los lotes de un descuento por expiración deben sumar exactamente el stock del producto.
- **Mensaje de CP-934:** lleva el punto final que ya tiene en el modelo.
- **Nombres:** se agregaron a D-471, D-472 y D-479 los nombres que usan las pruebas: el formulario en la plantilla (`form`), los datos mostrados (`precio_<código>` y `porcentaje_<código>`) y la forma de `EnlaceReserva.reservar`.
- **Anuncio de la falla (D-476):** el detalle es el cliente, porque la reserva no llegó a tener código.

Black reacomodó algunas líneas de las pruebas nuevas.
