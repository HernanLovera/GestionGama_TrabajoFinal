# Pruebas — Mutación 39 — Ventas

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Alcance** | Paso 2a del plan de informes: la anulación (D-1052, D-1053), las reglas de la venta y de la reserva en el modelo y en la base (D-1056, D-1057), la migración de los datos (D-1058), las fechas de la reserva (D-1054) y las pantallas (D-1055) |
| **Pruebas** | Para cada mutante, los archivos de pruebas del modelo, la anulación, las reservas, las cancelaciones automáticas, la confirmación, el cobro, las pantallas de ventas y reservas y el admin |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_38.md](Pruebas_Mutacion_Ventas_38.md) |
| **Implementación** | [IMPL-186](../implementaciones/IMPL-186_fechas_de_anulacion_y_de_la_reserva.md) |
| **Método** | 33 mutantes, en una copia del proyecto igual a él: cada uno cambia una regla, se corren las pruebas y se restaura. Sin mutantes no falla ninguna. El que sobrevivió se repitió con el caso cambiado. |

---

## 1. Resultado

**Los 33 mutantes, detectados: 32 en la primera corrida y F02 con el cambio de CP-965 (respuesta 732).**

| Mutante | Qué cambia | Dónde | Primera corrida | Después |
|---|---|---|---|---|
| A01 | anular deja la ganancia en 0 | `models.py` | Detectado por CP-645, CP-646, CP-649, CP-652, CP-764, CP-765, CP-775, CP-1704, CP-1969 y CP-1970 | — |
| A02 | anular no guarda la fecha | `models.py` | Detectado por CP-645, CP-646, CP-1969 y CP-1970 | — |
| A03 | la devolución tiene pérdida por anulación | `models.py` | Detectado por CP-645, CP-647, CP-1012, CP-1969 y otros 38 casos | — |
| A04 | la pérdida por anulación sin la pérdida de la venta | `models.py` | Detectado por CP-647 | — |
| A05 | anular mueve la pérdida | `models.py` | Detectado por CP-647 | — |
| V01 | una anulada sin fecha | `models.py` | Detectado por CP-1966 | — |
| V02 | una exitosa con fecha | `models.py` | Detectado por CP-1966 | — |
| V03 | una exitosa con pérdida por anulación | `models.py` | Detectado por CP-1966 | — |
| V04 | una devolución con pérdida por anulación | `models.py` | Detectado por CP-1966 | — |
| V05 | la pérdida por anulación negativa en el modelo | `models.py` | Detectado por CP-1966 | — |
| R01 | una pendiente con fecha de finalización | `models.py` | Detectado por CP-1967 | — |
| R02 | una finalizada sin fecha | `models.py` | Detectado por CP-1967 | — |
| B01 | la base no controla la fecha de una anulada | migración 0007 | Detectado por CP-1966 | — |
| B02 | la base no controla la fecha de una exitosa | migración 0007 | Detectado por CP-1966 | — |
| B03 | la base no controla la pérdida por anulación de una exitosa | migración 0007 | Detectado por CP-1966 | — |
| B04 | la base no controla la devolución | migración 0007 | Detectado por CP-1966 | — |
| B05 | la base admite la pérdida por anulación negativa | migración 0007 | Detectado por CP-1966 | — |
| B06 | la base no controla la pendiente | migración 0007 | Detectado por CP-1967 | — |
| B07 | la base no controla la finalizada | migración 0007 | Detectado por CP-1967 | — |
| G01 | la migración no completa la fecha de anulación | migración 0007 | Detectado por CP-652, CP-795 y CP-1968 | — |
| G02 | la migración deja la pérdida en la venta | migración 0007 | Detectado por CP-1968 | — |
| G03 | la confirmada toma la fecha de la reserva | migración 0007 | Detectado por CP-1968 | — |
| G04 | deshacer no devuelve la pérdida | migración 0007 | Detectado por CP-1968 | — |
| F01 | cancelar a mano no guarda la fecha del reloj | `models.py` | Detectado por CP-792 | — |
| F02 | confirmar toma el reloj y no la fecha de la venta | `models.py` | Sobrevivía (el reloj y la venta coincidían) | Detectado por CP-965 |
| F03 | la cancelación al vencer guarda la fecha de la reserva | `servicios.py` | Detectado por CP-1664 | — |
| F04 | la cancelación por descuento guarda la fecha de la reserva | `servicios.py` | Detectado por CP-949 | — |
| P01 | la lista no muestra la pérdida por anulación | `_tabla_ventas.html` | Detectado por CP-1969 | — |
| P02 | la lista no muestra la fecha de anulación | `_tabla_ventas.html` | Detectado por CP-1969 | — |
| P03 | Ver productos no muestra la pérdida por anulación | `_detalle_venta.html` | Detectado por CP-1970 | — |
| P04 | Ver productos no muestra la fecha de anulación | `_detalle_venta.html` | Detectado por CP-1970 | — |
| P05 | la reserva muestra la finalización siempre | `_detalle_reserva.html` | Detectado por CP-1971 | — |
| P06 | la reserva muestra la fecha de hecha como finalización | `_detalle_reserva.html` | Detectado por CP-1971 | — |

## 2. Observaciones

- **F02:** CP-965 y CP-994 confirmaban con la hora del reloj, así que la fecha de la venta y la del reloj eran la misma. `confirmar` admite una fecha y hora explícita; se cambió el paso 2 de CP-965 para confirmar a las 10:00 con el reloj en las 10:05 (respuesta 733). Pasa con el código y falla con el mutante.
