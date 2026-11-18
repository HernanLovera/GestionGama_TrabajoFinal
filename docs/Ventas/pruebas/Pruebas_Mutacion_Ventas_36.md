# Pruebas — Mutación 36 — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La reserva pasiva, paso 2: armar la venta con lo reservado (D-936, D-937), el reparto del descuento con los lotes reservados (D-939) y el descuento de los lotes salteando lo reservado (D-940) |
| **Pruebas** | Para cada mutante, solo los casos que verifican esa regla (CP-1669 a CP-1680 y los de las reservas) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_35.md](Pruebas_Mutacion_Ventas_35.md) |
| **Implementación** | [IMPL-162](../implementaciones/IMPL-162_reserva_pasiva_paso2.md) |
| **Método** | 10 mutantes, en una copia del proyecto igual a él: cada uno cambia una regla, se corren sus casos y se restaura. Los que sobrevivieron se repitieron con los casos nuevos. |

---

## 1. Resultado

**Los 10 mutantes, detectados: 7 en la primera corrida y 3 con los casos agregados (CP-1678 a CP-1680, respuesta 321).**

| Mutante | Qué cambia | Dónde | Primera corrida | Con los casos nuevos |
|---|---|---|---|---|
| A01 | armar no cancela las vencidas | `apps/ventas/models.py` | Detectado | `test_armar_la_venta_cancela_las_reservas_vencidas` | — |
| A02 | el disponible no resta lo reservado | `apps/ventas/models.py` | Detectado | `test_vender_lo_que_no_esta_reservado` | — |
| A03 | el mensaje nuevo también sin reservas | `apps/ventas/models.py` | Detectado | `test_vender_lo_que_no_esta_reservado` | — |
| A04 | un fraccionado por peso sin kilos | `apps/ventas/models.py` | Detectado | `test_lo_reservado_de_un_producto_por_peso` | — |
| A05 | un empaquetado por peso en kilos | `apps/ventas/models.py` | Sobrevivía (camino sin caso) | —  | Detectado por `test_lo_reservado_de_un_empaquetado_por_peso` |
| A06 | registrar y la orden no pasan por el control | `apps/ventas/models.py` | Detectado | `test_registrar_la_venta_respeta_lo_reservado` | — |
| R01 | el reparto no resta lo reservado del lote | `apps/descuentos/servicios.py` | Detectado | `test_el_reparto_con_los_lotes_reservados` | — |
| R02 | el reparto sin el mínimo 0 | `apps/descuentos/servicios.py` | Sobrevivía (camino sin caso) | —  | Detectado por `test_el_reparto_con_un_lote_por_debajo_de_lo_reservado` |
| L01 | descontar los lotes sin saltear lo reservado | `apps/inventario/models.py` | Detectado | `test_descontar_los_lotes_salteando_lo_reservado` | — |
| L02 | descontar los lotes sin saltear los que no tienen nada libre | `apps/inventario/models.py` | Sobrevivía (camino sin caso) | —  | Detectado por `test_descontar_con_un_lote_por_debajo_de_lo_reservado` |

## 2. Observaciones

- **A05** (un empaquetado por peso en kilos), **R02** (el reparto sin el mínimo 0) y **L02** (descontar sin saltear un lote sin nada libre) eran caminos sin caso: un empaquetado por peso reservado, y un lote que al cargar los lotes queda por debajo de sus unidades reservadas (bajar un lote no cancela la reserva). Se agregaron CP-1678, CP-1679 y CP-1680 (respuesta 321); los tres pasan con el código y fallan con su mutante.
- R02 y L02 parecían detectados en la primera corrida, pero por CP-952, que ya fallaba sin mutar (se corrige en el paso 3): se repitieron sin él y sobrevivían.
- La caja blanca completa de los pasos 1 y 2 (cobertura y caminos) quedó para más adelante, por decisión del autor.
