# Pruebas — Mutación 37 — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La reserva pasiva, paso 3: fraccionar solo lo no reservado (D-941) y la ventana del fraccionamiento con paquetes reservados (D-942) |
| **Pruebas** | Para cada mutante, solo los casos que verifican esa regla (CP-1681 a CP-1685; las pruebas de fraccionar de inventario para los mensajes sin reservas) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_36.md](Pruebas_Mutacion_Ventas_36.md) |
| **Implementación** | [IMPL-163](../implementaciones/IMPL-163_reserva_pasiva_paso3.md) |
| **Método** | 11 mutantes, en una copia del proyecto igual a él: cada uno cambia una regla, se corren sus casos y se restaura. El que sobrevivió por falta de caso se repitió con el paso agregado. |

---

## 1. Resultado

**9 detectados en la primera corrida; F11 detectado con el paso agregado a CP-1683 (respuesta 332); F04 ya no aplica: el código que mutaba se quitó (respuesta 333).**

| Mutante | Qué cambia | Dónde | Primera corrida | Después |
|---|---|---|---|---|
| F01 | fraccionar no cancela las vencidas | `apps/inventario/models.py` | Detectado por `test_fraccionar_cancela_antes_las_reservas_vencidas` | — |
| F02 | el modelo no resta lo reservado | `apps/inventario/models.py` | Detectado por `test_fraccionar_mas_de_lo_no_reservado` | — |
| F03 | el formulario no resta lo reservado | `apps/inventario/forms.py` | Detectado por `test_el_recuadro_con_los_paquetes_reservados` | — |
| F04 | el formulario sin el mínimo 0 | `apps/inventario/forms.py` | Sobrevivía (equivalente) | Se quitó el mínimo 0 del código |
| F05 | el error sin lo reservado | `apps/inventario/forms.py` | Detectado por `test_el_error_de_la_cantidad_con_paquetes_reservados[plural]` | — |
| F06 | el error nombra lo reservado también sin reservas | `apps/inventario/forms.py` | Detectado por `test_cancelar_con_una_cantidad_alterada` (inventario) | — |
| F07 | la ventana se abre con todo reservado | `apps/inventario/views/productos.py` | Detectado por `test_todos_los_paquetes_reservados` | — |
| F08 | el recuadro sin lo reservado | `_modal_fraccionar.html` | Detectado por `test_el_recuadro_con_los_paquetes_reservados` | — |
| F09 | el recuadro nombra lo reservado también sin reservas | `_modal_fraccionar.html` | Detectado por `test_el_recuadro_con_los_paquetes_reservados` | — |
| F10 | el recuadro muestra el stock | `_modal_fraccionar.html` | Detectado por `test_el_recuadro_con_los_paquetes_reservados` | — |
| F11 | el singular del recuadro según el stock | `_modal_fraccionar.html` | Sobrevivía (camino sin caso) | Detectado por el paso 3 de CP-1683 |

## 2. Observaciones

- **F04:** el stock puede quedar por debajo de lo reservado (un lote vencido baja el stock y una reserva por plazo sigue pendiente), pero entonces los disponibles son menos de 1 y la ventana no se abre: avisa que no hay paquetes disponibles. El número nunca llega a mostrarse, así que el mínimo 0 no cambiaba nada. El autor decidió quitarlo (respuesta 333).
- **F11:** con un solo paquete disponible y otros reservados, el recuadro decía "1 paquetes". Se agregó el paso 3 a CP-1683 (11 bolsas reservadas de 12; respuesta 332): pasa con el código y falla con el mutante.
