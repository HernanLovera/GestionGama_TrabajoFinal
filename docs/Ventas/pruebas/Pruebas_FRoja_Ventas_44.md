# Pruebas — Fase roja 44 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Gestión de ventas: paso 2a del plan de informes, la fecha de anulación, la ganancia que se conserva, la pérdida de la anulación y las fechas de la reserva (D-1052 a D-1058) |
| **Pruebas** | Nuevas: CP-1966 a CP-1968 (`apps/ventas/tests/test_models.py`), CP-1969 (`test_vistas_ventas.py`), CP-1970 (`test_vistas_detalle.py`), CP-1971 (`test_vistas_reservas.py`). Adaptadas: CP-587, CP-645 a CP-647, CP-649, CP-650, CP-652, CP-654, CP-764, CP-765 y CP-1704. Ampliadas: CP-792, CP-949, CP-965, CP-994, CP-1012 y CP-1664. Los ayudantes de ventas, clientes, descuentos, inventario e informes, con los datos nuevos. |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_43.md](Pruebas_FRoja_Ventas_43.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 722 a 731, 20/11/2026; documento y pruebas, 21/11/2026), con la corrección de la hora de CP-792 (04/11/2026 a las 10:00, la del reloj que ya fija esa prueba). |

---

## 1. Ejecución

En el proyecto: `pytest apps/clientes apps/comun apps/descuentos/tests/test_reservas_pendientes.py apps/informes apps/inventario/tests/test_models.py apps/ventas` (los archivos con pruebas afectadas). El hook black pasa con las pruebas.

## 2. Resumen

**196 fallan, 328 no cargan (error al preparar los datos) y 879 pasan.** Todas por lo que falta implementar:

| Causa | Pruebas |
|---|---|
| `Venta` no tiene `fecha_hora_anulacion` ni `perdida_anulacion` (al guardar los datos de prueba o en la prueba) | 248 |
| `Reserva` no tiene `fecha_hora_reservado` ni `fecha_hora_finalizacion` | 245 |
| `Venta` no tiene `perdida_anulacion` ni `fecha_hora_anulacion` al leerlas | 27 |
| `Reserva` no tiene `fecha_hora_reservado` al leerla | 2 |
| Las pantallas no muestran la ganancia que se conserva (CP-1969, CP-1970) | 2 |

Las que pasan son las demás de esos archivos, que no dependen del cambio.

## 3. Por archivo

| Archivo | Fallan o no cargan |
|---|---|
| `apps/clientes/tests/` (admin, alta de la reserva, modelos, reserva del cliente, ABM) | 19 |
| `apps/descuentos/tests/test_reservas_pendientes.py` | 7 |
| `apps/informes/tests/test_models.py` | 3 |
| `apps/inventario/tests/test_models.py` | 1 |
| `apps/ventas/tests/test_models.py` | 289 |
| `apps/ventas/tests/` (las demás) | 205 |
