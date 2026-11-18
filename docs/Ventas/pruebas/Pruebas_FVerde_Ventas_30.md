# Pruebas — Fase verde 30 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con Mercado Pago (paso 10d) |
| **Pruebas** | Todas las del proyecto; detalle de CP-990 a CP-1007, CP-974 y CP-975 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_38.md](Pruebas_FRoja_Ventas_38.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (08/11/2026), verificada antes en una copia (suite completa, `check`, `makemigrations --check` y hooks de pre-commit) y aplicada con respaldo de los archivos reemplazados: el dato `OrdenPago.reserva` (migración `ventas.0006_orden_pago_reserva`); `OrdenPago.crear_de_reserva`; `aprobar` registra la venta de la reserva; en `Reserva`, `orden_pendiente`, `registrar_venta` y `apartar_stock` (que usa también la confirmación con efectivo), y el control del cobro en curso en `controlar_estado` (que usa ahora `cancelar`); la revisión de las reservas saltea las que tienen un cobro en curso; `ConfirmarReservaForm` acepta Mercado Pago (con la casilla, solo efectivo) y `OrdenCajeroForm` recibe la reserva; `aprobar_y_anunciar` en el webhook; las tres vistas y direcciones del cobro de la reserva, con `ventana_de_confirmacion_mp` y `resultado_del_cobro`, y la ventana. **Base real migrada** con respaldo previo (`respaldos/gamagestion_antes_orden_pago_reserva_20261108.dump`), con el permiso del autor. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2326** |
| Pasaron (`.`) | **2320** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Hooks de pre-commit, `check` y `makemigrations --check`: sin problemas. Cobertura: `apps/ventas/forms.py` 100 %; `apps/ventas/views/reservas.py` 99 % (sin cubrir, las líneas 206 y 285: la reserva que deja de poder confirmarse entre el rechazo del cobro y la vuelta a la ventana, y el rechazo del modelo al crear la orden); `apps/ventas/views/cobro.py` 99 % (la línea 57: el rechazo de la aprobación de la orden de una reserva). Ver la mutación 30.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-990 a CP-998 | 10 | PASARON |
| CP-999 a CP-1007 | 9 | PASARON |
| CP-974 y CP-975 (ajustados) | 2 | PASARON |

## 3. Ajustes de las pruebas

- **CP-994, al implementar:** la prueba cambiaba el precio de compra de TOR001 con el objeto del producto cargado al principio, que tenía en memoria el stock anterior a la orden; al guardarse, el stock volvía a 30. Ahora lee el producto de la base, como la pantalla de la modificación. Lo que verifica no cambia. Lo que mostró (que la modificación de un producto guarda el stock que tenía en memoria) quedó anotado, por pedido del autor, para corregirlo en inventario más adelante.
- **CP-1007:** sin la restricción de `OrdenCajeroForm`, falla (la consulta del estado de la venta común acepta la orden de la reserva); con ella, pasa. Se comprobó en la copia.
- **Al revisar la implementación, por pedido del autor:** la función de la ventana del cobro con Mercado Pago se llama `ventana_de_confirmacion_mp`.
