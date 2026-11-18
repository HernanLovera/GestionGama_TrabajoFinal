# Pruebas — Mutación 21 — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: la pestaña de reservas (paso 9b, D-399 a D-404) |
| **Código mutado** | `apps/ventas/models.py` (`Reserva`), la migración `0004_reserva_subtotal_y_descuento.py` (las restricciones de la base), `apps/ventas/forms.py` (`FiltroReservasForm`), `apps/ventas/views/ventas.py` (`mostrar_reservas` y `productos_reserva`), `apps/ventas/urls.py`, `ventas.html`, `_respuesta_filtrado.html`, `_tabla_reservas.html` y `_detalle_reserva.html` |
| **Pruebas** | `apps/ventas/tests/test_vistas_reservas.py`, `TestReserva` de `test_models.py`, `test_vistas_ventas.py` y `test_vistas_detalle.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_21.md](Pruebas_FVerde_Ventas_21.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Las restricciones de la base se mutan en la migración, porque la base de pruebas se arma con las migraciones (se crea de nuevo en cada corrida). Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

Los mismos 61 mutantes de la [mutación 20](Pruebas_Mutacion_Ventas_20.md), con CP-661 y CP-790 reforzados.

| Dato | Valor |
|---|---|
| Mutantes | **61** |
| Detectados | **59** |
| Sobreviven | **2** |

| Grupo | Mutantes | Detectados |
|---|---|---|
| Modelo: la validación y los datos (M01 a M05) | 5 | 5 |
| La base: las restricciones de la migración (G01 a G04) | 4 | 3 |
| El formulario (F01 a F09) | 9 | 8 |
| La vista de la pestaña (V01 a V14) | 14 | 14 |
| La ventana de los productos (P01 a P04) | 4 | 4 |
| La pantalla: título, contador y filtros (H01 a H07) | 7 | 7 |
| La lista parcial (R01, R02) | 2 | 2 |
| La tabla (T01 a T09) | 9 | 9 |
| La ventana (D01 a D06) | 6 | 6 |
| La dirección (U01) | 1 | 1 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| G03 la base admite un subtotal negativo | Se quita de la restricción de la base el subtotal no negativo. | **Equivalente.** Las otras restricciones (total = subtotal − descuento, descuento no negativo y total no negativo) ya impiden un subtotal negativo. El autor decidió dejar la restricción, igual que en la venta. |
| F08 el código sin largo máximo | La búsqueda acepta más de 30 caracteres. | **Equivalente.** Un texto más largo que un código nunca coincide con ninguno: la pantalla muestra lo mismo. |

H01, H07 y U01, que sobrevivían en la mutación 20, ahora se detectan.

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/paso9r/mut_a.log`, `mut_b.log` y `mut_c.log`).
