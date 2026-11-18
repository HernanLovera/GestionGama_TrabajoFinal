# Pruebas — Fase roja 37 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con efectivo (paso 10c) |
| **Pruebas** | `apps/ventas/tests/test_confirmar_reserva.py` (CP-965 a CP-972), `apps/ventas/tests/test_vistas_confirmar_reserva.py` (CP-973 a CP-980) y, en `test_vistas_cancelar_reserva.py`, las pruebas de CP-797 y CP-803 ajustadas al permiso único; los datos, en `apps/ventas/tests/conftest.py` |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-504 a D-508, D-512, D-513, sección 22) y [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-509 a D-511, sección 15; D-406, CP-797 y CP-803) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_27.md](Pruebas_Mutacion_Ventas_27.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (08/11/2026). |

---

## 1. Ejecución

En el proyecto: **35 pruebas, 19 fallan y 16 pasan.** Las que pasan son las demás de la cancelación del paso 10a, que no cambian.

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| La confirmación en el modelo (CP-965 a CP-972) | 9 | `Reserva` todavía no tiene `confirmar`. |
| Las pantallas de la confirmación (CP-973 a CP-980) | 8 | No existen las direcciones de la confirmación. |
| CP-797 | 1 | El botón Confirmar no pide su ventana, y sin el permiso sigue apareciendo. |
| CP-803 | 1 | El aviso todavía es el del permiso de cancelar reservas. |

Todas fallan por lo que falta implementar.

Al escribir las pruebas se agregaron a D-510 los nombres de las cuatro direcciones (como los de la cancelación), y los datos de las reservas de las promociones pasaron al `conftest.py` de ventas, para usarlos desde los dos archivos nuevos. Black reacomodó algunas líneas.
