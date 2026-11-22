# Pruebas — Fase verde 38 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Gestión de ventas: paso 2a del plan de informes, la fecha de anulación, la ganancia que se conserva, la pérdida de la anulación y las fechas de la reserva (D-1052 a D-1058) |
| **Pruebas** | Todas las del proyecto; detalle de las nuevas (CP-1966 a CP-1971), las adaptadas (CP-587, CP-645 a CP-647, CP-649, CP-650, CP-652, CP-654, CP-764, CP-765 y CP-1704) y las ampliadas (CP-792, CP-949, CP-965, CP-994, CP-1012 y CP-1664) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-1052 a D-1054 y D-1056 a D-1058, sección 28), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-1055), [PRUEBAS_informes_modelos.md](../../Informes/pruebas/PRUEBAS_informes_modelos.md) (los datos), [Casos_recorrido_por_CU.md](../../../Extras/Casos_recorrido_por_CU.md) (CP-1704) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_44.md](Pruebas_FRoja_Ventas_44.md) |
| **Implementación** | [IMPL-186](../implementaciones/IMPL-186_fechas_de_anulacion_y_de_la_reserva.md) |
| **Cambios en el proyecto** | La implementación y la migración `ventas/0007_fechas_de_anulacion_y_de_la_reserva`, aplicada con el permiso del autor después del respaldo `gamagestion_antes_fechas_de_anulacion_20261121.dump`, 21/11/2026; después, el cambio de CP-965 por la mutación (respuestas 732 y 733). |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: **2212 pasan y 1 omitida (CP-281); 1619 pasan. En total, 3831 pasan, 0 fallan y 1 omitida.** Pasan las pruebas que fallaban o no cargaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra migraciones pendientes.

Al aplicar la migración en la base local, las 3 reservas anuladas quedaron con la fecha en que se hicieron como fecha de finalización; no había ventas anuladas ni reservas confirmadas.

Después, el cambio de CP-965 (respuesta 733): `test_confirmar_reserva.py` entero, **18 pasan.**

## 2. Lo que cambió desde la fase roja

- Las pruebas que fallaban o no cargaban pasan.
- **CP-965** (respuestas 732 y 733): la confirmación se hace con el reloj en las 10:05 indicando como fecha y hora las 10:00; la venta y la finalización de la reserva quedan en las 10:00. Antes el reloj y la venta coincidían, y no distinguía que la finalización tome la fecha de la venta y no la del reloj (mutante F02, [Pruebas_Mutacion_Ventas_39.md](Pruebas_Mutacion_Ventas_39.md)).
