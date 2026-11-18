# Pruebas — Fase verde 20 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: la pestaña de reservas (paso 9b) |
| **Pruebas** | Todas las del proyecto; detalle de CP-575 a CP-576, CP-655 a CP-656, CP-661, CP-777 a CP-791 y CP-108 de inventario |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_28.md](Pruebas_FRoja_Ventas_28.md) |
| **Cambio previo a esta ejecución** | Implementación aprobada por el autor (06/11/2026) y aplicada al proyecto: el subtotal y el descuento total de la reserva con sus reglas (migración `ventas.0004`), `FiltroReservasForm`, la pestaña de reservas (`mostrar_reservas`), la ventana `productos_reserva` y sus plantillas. La constante `VENTAS_POR_PAGINA` pasó a llamarse `VENTAS_RESERVAS_POR_PAGINA`, a pedido del autor. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1952** |
| Pasaron (`.`) | **1946** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Cobertura de `apps/ventas/forms.py` y `apps/ventas/views/ventas.py`: **100 %**. En `apps/ventas/models.py` lo nuevo está cubierto; la línea 132 sin cubrir es `Reserva.__str__`, que ya no se cubría antes.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-575 (ajustado) | 1 | PASÓ |
| CP-576 (datos ajustados) | 11 | PASARON |
| CP-777 (nuevo) | 11 | PASARON |
| CP-655, CP-656 y CP-108 de inventario (solo cambiaron los datos de la reserva) | 4 | PASARON |
| CP-661 (reescrito) y CP-778 a CP-786, CP-791 (sección 10) | 26 | PASARON |
| CP-787 a CP-790 (sección 11) | 4 | PASARON |

**Interpretación.** Todos los casos del paso 9b pasan, y el resto del proyecto sigue pasando: antes eran 1906; se suman los 30 de la pestaña de reservas y los 11 de CP-777, y se resta la prueba de CP-661 que se reemplazó. Las 6 omitidas son las mismas de las ejecuciones anteriores.

La base real se migró con la autorización del autor (06/11/2026): respaldo `GamaGestion/respaldos/gamagestion_antes_subtotal_reserva_20261106.dump` (`pg_dump`, 37 tablas con datos) y `manage.py migrate ventas`, que aplicó `0004_reserva_subtotal_y_descuento`. La base no tenía reservas: no se modificó ningún dato.
