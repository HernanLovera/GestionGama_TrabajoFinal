# Pruebas — Mutación 38 — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La reserva pasiva, pasos 4 y 5: lo disponible en el enlace (D-943), el mensaje después de reservar (D-944), la reserva vencida al confirmarla o cancelarla (D-945) y la pestaña (D-946) |
| **Pruebas** | Para cada mutante, solo los casos que verifican esa regla (CP-1686 a CP-1697 y CP-923) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_37.md](Pruebas_Mutacion_Ventas_37.md) |
| **Implementación** | [IMPL-164](../implementaciones/IMPL-164_reserva_pasiva_pasos4y5.md) |
| **Método** | 12 mutantes, en una copia del proyecto igual a él: cada uno cambia una regla, se corren sus casos y se restaura. El que sobrevivió se repitió con el caso agregado. |

---

## 1. Resultado

**Los 12 mutantes, detectados: 11 en la primera corrida y E06 con el caso agregado (CP-1697, respuesta 352).**

| Mutante | Qué cambia | Dónde | Primera corrida | Después |
|---|---|---|---|---|
| E01 | el plazo no resta lo reservado | `apps/clientes/models.py` | Detectado por `test_lo_disponible_en_un_plazo` | — |
| E02 | el lote no resta lo reservado de ese lote | `apps/clientes/models.py` | Detectado por `test_lo_disponible_en_una_expiracion_por_lote` | — |
| E03 | un lote sin unidades libres se ofrece | `apps/clientes/models.py` | Detectado por `test_lo_disponible_en_una_expiracion_por_lote` | — |
| E04 | la expiración sin el tope del stock | `apps/clientes/models.py` | Detectado por `test_el_tope_del_stock_en_una_expiracion` | — |
| E05 | reservar no cancela las vencidas | `apps/clientes/models.py` | Detectado por `test_reservar_cancela_antes_las_reservas_vencidas` | — |
| E06 | reservar no vence los cobros | `apps/clientes/models.py` | Sobrevivía (camino sin caso) | Detectado por `test_reservar_vence_antes_los_cobros_pasados_de_plazo` |
| E07 | el mensaje sin las 48 horas | `apps/clientes/views/clientes.py` | Detectado por `test_aceptar_registra_la_reserva` | — |
| V01 | controlar el estado sin el vencimiento | `apps/ventas/models.py` | Detectado por `test_confirmar_una_reserva_vencida` | — |
| V02 | a las 48 horas justas todavía no venció | `apps/ventas/models.py` | Detectado por `test_confirmar_una_reserva_vencida` | — |
| V03 | el error sin cancelar la reserva | `apps/ventas/models.py` | Detectado por `test_confirmar_una_reserva_vencida` | — |
| V04 | cancelar deshace la cancelación por vencida | `apps/ventas/models.py` | Detectado por `test_cancelar_una_reserva_vencida` | — |
| P01 | la pestaña no cancela las vencidas | `apps/ventas/views/ventas.py` | Detectado por `test_la_pestana_cancela_las_reservas_vencidas` | — |

## 2. Observaciones

- **E06:** una orden de Mercado Pago pasada de plazo sigue pendiente en la base hasta que algo la vence; mientras tanto aparta sus unidades y traba la cancelación de su reserva vencida. Sin vencerla antes, reservar con el enlace veía menos stock y no cancelaba la reserva. Se agregó CP-1697 (respuesta 352): pasa con el código y falla con el mutante.
