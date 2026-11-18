# Pruebas — Fase roja 38 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con Mercado Pago (paso 10d) |
| **Pruebas** | `apps/ventas/tests/test_cobro_reserva.py` (CP-990 a CP-998), `apps/ventas/tests/test_vistas_cobro_reserva.py` (CP-999 a CP-1007) y, en `test_vistas_confirmar_reserva.py`, las pruebas de CP-974 y CP-975 ajustadas |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-515 a D-521, sección 23) y [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-522 a D-525, sección 16; D-489, D-510, CP-974 y CP-975) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_29.md](Pruebas_Mutacion_Ventas_29.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (08/11/2026). |

---

## 1. Ejecución

En el proyecto: **29 pruebas, 21 fallan y 8 pasan.** Las que pasan son las demás de la confirmación con efectivo (paso 10c), que no cambian.

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| La orden de una reserva en el modelo (CP-990 a CP-998) | 10 | `OrdenPago` todavía no tiene `crear_de_reserva`. |
| Las pantallas del cobro (CP-1000 a CP-1005) y CP-1007 | 7 | La orden todavía no tiene el dato `reserva`: las pruebas la buscan por su reserva. |
| CP-974, CP-975 y CP-999 | 3 | &quot;Mercado Pago&quot; todavía está deshabilitado. |
| CP-1006 | 1 | Aceptar con Mercado Pago todavía se rechaza: no se intenta crear la orden. |

Todas fallan por lo que falta implementar.

Los campos de los pedidos del cobro (`orden`, `resultado`) y el webhook son los del cobro de la venta común (D-378, D-379). Black reacomodó algunas líneas.

CP-1007 (la restricción de `OrdenCajeroForm`, aprobada por el autor junto con los elementos nuevos de la implementación) se agregó después; falla por la misma razón. Que detecte la falta de la restricción se comprobó en la copia, con la implementación y sin la restricción (ver la fase verde 30).
