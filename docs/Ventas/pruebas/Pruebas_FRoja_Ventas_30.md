# Pruebas — Fase roja 30 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: cancelar una reserva (paso 10a) |
| **Pruebas** | `apps/ventas/tests/test_reservas.py` (nuevo: CP-792 a CP-796); `apps/ventas/tests/test_vistas_cancelar_reserva.py` (nuevo: CP-797 a CP-804); `apps/ventas/tests/test_vistas_reservas.py` (CP-781 ajustado) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (sección 19), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (sección 12 y CP-781) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_29.md](Pruebas_FRoja_Ventas_29.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Ejecución

En el proyecto, con los dos archivos nuevos y la prueba de CP-781:

| Resultado | Ejecuciones |
|---|---|
| Fallan | 27 |
| Pasan | 0 |

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| Cancelar la reserva en el modelo (CP-792 a CP-796) | 8 | `Reserva` todavía no tiene `cancelar`. |
| Las pantallas de la cancelación (CP-797 a CP-804) | 18 | Las direcciones `ventas:cancelar_reserva` y `ventas:aplicar_cancelacion_reserva` no existen (`NoReverseMatch`). En CP-802, además, `Reserva` no tiene `cancelar`. |
| Columna Acciones (CP-781) | 1 | El botón &quot;Cancelar reserva&quot; todavía no pide su ventana. |

Todas fallan por lo que falta implementar. Como la falta de las direcciones y del método tapa los demás motivos, se corrió una segunda fase roja en una copia con un esqueleto ([Pruebas_FRoja_Ventas_31.md](Pruebas_FRoja_Ventas_31.md)).
