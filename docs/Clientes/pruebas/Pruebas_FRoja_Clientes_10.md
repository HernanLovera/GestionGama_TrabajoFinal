# Pruebas — Fase roja 10 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5), casos agregados al revisar la implementación |
| **Pruebas** | `apps/clientes/tests/test_reserva_cliente.py` (CP-927, pasos 4 a 6), `apps/clientes/tests/test_alta_reserva.py` (CP-935) y, en ventas, `apps/ventas/tests/test_models.py` (CP-583, el item de reserva con descuento por expiración) |
| **Documentos de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (CP-927, D-471), [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (CP-935) y [PRUEBAS_ventas_modelos.md](../../Ventas/pruebas/PRUEBAS_ventas_modelos.md) (CP-583) |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_9.md](Pruebas_FRoja_Clientes_9.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (08/11/2026). |

---

## 1. Por qué se agregan

Al verificar la implementación en una copia:
- **CP-583 (ventas):** dos de sus pruebas fallaban. Arman un item de reserva con el descuento por expiración "Liquidación látex" sin la fecha del lote, que la regla nueva (D-480) rechaza. El sistema hace lo correcto: el item de reserva con descuento por expiración ahora lleva la fecha de su lote (30/10/2026). El item de la venta no cambia.
- **CP-927, pasos 4 a 6:** valores alterados que no se pueden leer como números (una cantidad "abc", "NaN" o un número enorme, y un precio mostrado "abc" o "NaN"). Ninguna prueba los recorría. Con ellos se agrega a D-471 el mensaje "La cantidad debe ser un número." (el de ventas), aprobado por el autor.
- **CP-935:** los rechazos del alta de la reserva cuando algo cambió entre la validación y el registro. Solo ocurren en ese caso, así que ninguna prueba de la página los recorría.

## 2. Ejecución

En el proyecto:

| Pruebas | Fallan | Por qué |
|---|---|---|
| CP-927, pasos 4 a 6 | 1 | No existen las direcciones de la página. |
| CP-935 | 5 | `EnlaceReserva` todavía no tiene `reservar`. |
| CP-583, el item de reserva con descuento por expiración | 4 | `ItemReserva` todavía no tiene `fecha_expiracion_lote`. |

Las demás pruebas de los items de CP-583 a CP-585 pasan (122). Todas las que fallan lo hacen por lo que falta implementar. Black reacomodó algunas líneas de las pruebas nuevas.
