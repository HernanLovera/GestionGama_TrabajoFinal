# Pruebas — Mutación 35 — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La reserva pasiva, paso 1: lo reservado (D-929, D-930), la duración (D-931), la cancelación de las vencidas (D-932), su correo (D-933) y la tarea (D-934) |
| **Pruebas** | Para cada mutante, solo los casos de la sección 25 que verifican esa regla (CP-1660 a CP-1668) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_34.md](Pruebas_Mutacion_Ventas_34.md) |
| **Implementación** | [IMPL-161](../implementaciones/IMPL-161_reserva_pasiva_paso1.md) |
| **Método** | 17 mutantes, en una copia del proyecto igual a él: cada uno cambia una regla, se corren sus casos y se restaura. |

---

## 1. Resultado

**Los 17 mutantes, detectados.**

| Mutante | Qué cambia | Dónde | Resultado | La prueba que falla |
|---|---|---|---|---|
| R01 | las reservas no pendientes cuentan | `apps/ventas/servicios.py` | Detectado | `test_las_unidades_reservadas_de_un_producto` |
| R02 | a las 48 horas justas todavía cuenta | `apps/ventas/servicios.py` | Detectado | `test_una_reserva_vencida_no_cuenta` |
| R03 | las vencidas cuentan | `apps/ventas/servicios.py` | Detectado | `test_una_reserva_vencida_no_cuenta` |
| R04 | cuenta la reserva con un cobro en curso | `apps/ventas/servicios.py` | Detectado | `test_una_reserva_con_un_cobro_en_curso_no_cuenta` |
| R05 | por lote incluye los items sin lote | `apps/ventas/servicios.py` | Detectado | `test_las_unidades_reservadas_de_cada_lote` |
| R06 | por lote no suma los items del mismo lote | `apps/ventas/servicios.py` | Detectado | `test_las_unidades_reservadas_de_cada_lote` |
| V01 | a las 48 horas justas no vence | `apps/ventas/servicios.py` | Detectado | `test_cancelar_las_reservas_vencidas` |
| V02 | cancela las no pendientes | `apps/ventas/servicios.py` | Detectado | `test_la_cancelacion_espera_a_una_confirmacion_en_curso` |
| V03 | cancela con un cobro en curso | `apps/ventas/servicios.py` | Detectado | `test_una_reserva_vencida_con_un_cobro_en_curso` |
| V04 | no bloquea la reserva | `apps/ventas/servicios.py` | Detectado | `test_la_cancelacion_espera_a_una_confirmacion_en_curso` |
| V05 | el correo sin la razón del vencimiento | `apps/ventas/servicios.py` | Detectado | `test_cancelar_las_reservas_vencidas` |
| V06 | sin anuncio | `apps/ventas/servicios.py` | Detectado | `test_cancelar_las_reservas_vencidas` |
| C01 | el texto de la vencida no se elige | `apps/clientes/tasks.py` | Detectado | `test_cancelar_las_reservas_vencidas` |
| C02 | el aviso no pasa vencida a la tarea | `apps/clientes/servicios.py` | Detectado | `test_cancelar_las_reservas_vencidas` |
| D01 | la duración no es de 48 horas | `apps/ventas/models.py` | Detectado | `test_una_reserva_vencida_no_cuenta` |
| P01 | la tarea corre cada minuto | `config/settings/base.py` | Detectado | `test_la_tarea_de_cada_hora` |
| P02 | la tarea no cancela | `apps/ventas/tasks.py` | Detectado | `test_la_tarea_de_cada_hora` |

## 2. Observaciones

- No hubo mutantes equivalentes ni huecos: cada regla del paso 1 la verifica al menos un caso.
