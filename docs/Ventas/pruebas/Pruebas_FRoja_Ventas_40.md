# Pruebas — Fase roja 40 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de ventas: la reserva pasiva, paso 1 (las unidades reservadas y el vencimiento de las reservas) |
| **Pruebas** | `apps/ventas/tests/test_cancelacion_automatica.py`, sección 25 (CP-1660 a CP-1668) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-928 a D-935, sección 25) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_39.md](Pruebas_FRoja_Ventas_39.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (respuestas 307 y 309, 17/11/2026). |

---

## 1. Ejecución

En el proyecto, el archivo entero: **29 pruebas; las 10 nuevas fallan y las 19 que ya estaban pasan.**

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| CP-1660 a CP-1662 | 3 | No existe `ventas.servicios.unidades_reservadas`. |
| CP-1663 | 1 | No existe `ventas.servicios.unidades_reservadas_por_lote`. |
| CP-1664 (los tres pasos), CP-1665, CP-1666 y CP-1667 | 5 | No existe `ventas.servicios.cancelar_reservas_vencidas`. |
| CP-1668 | 1 | La tarea `apps.ventas.tasks.cancelar_reservas_vencidas` no está programada. |

Todas fallan por lo que falta implementar.
