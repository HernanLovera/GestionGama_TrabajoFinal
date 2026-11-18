# Pruebas — Fase roja 43 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | La reserva pasiva, pasos 4 y 5: el enlace de la promoción con unidades reservadas, y la reserva vencida en la pestaña, al confirmarla y al cancelarla |
| **Pruebas** | `apps/ventas/tests/test_reserva_pasiva.py` (CP-1686 a CP-1696) y `apps/clientes/tests/test_reserva_cliente.py` (CP-923) |
| **Documentos de pruebas** | [PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md) (D-943, sección 15), [PRUEBAS_clientes_pantallas.md](../../Clientes/pruebas/PRUEBAS_clientes_pantallas.md) (D-944, sección 20, CP-923), [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-945, sección 27), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-946, sección 19) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_42.md](Pruebas_FRoja_Ventas_42.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (respuestas 335 a 347, 17/11/2026; en la 346, los datos corregidos de CP-1694 y CP-1696). |

---

## 1. Ejecución

En el proyecto, `test_reserva_pasiva.py` entero y la clase de CP-923: **40 pruebas; 11 fallan y 29 pasan** (las de los pasos anteriores, el resto de la clase de CP-923 y CP-1694).

## 2. Por qué fallan

| Pruebas que fallan | Por qué |
|---|---|
| CP-1686 a CP-1689 | El enlace ofrece el stock y los lotes enteros, sin apartar lo reservado. |
| CP-1690 | Reservar con el enlace no cancela antes las reservas vencidas. |
| CP-1691 | La página muestra los lotes y lo disponible sin apartar lo reservado. |
| CP-1692, CP-1693 | Confirmar y cancelar no controlan que la reserva haya vencido. |
| CP-1695 | La pestaña no cancela las reservas vencidas. |
| CP-1696 | Confirmar y cancelar desde la pestaña no controlan el vencimiento. |
| CP-923 | El mensaje después de reservar no dice que la reserva queda disponible durante 48 horas. |

Todas fallan por lo que falta implementar.

## 3. La que pasa

**CP-1694** (una reserva vencida con un cobro con Mercado Pago en curso): ya da el error del cobro y no se cancela. Se escribió para que la implementación lo mantenga.
