# Pruebas — Fase verde 14 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 29/10/2026 |
| **Módulo** | Gestión de ventas: el cobro con Mercado Pago con la pasarela simulada (paso 8), con sus puntos de contacto en inventario y descuentos |
| **Pruebas** | Todas las del proyecto; detalle de CP-691, CP-698 y CP-713 a CP-758 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_17.md](Pruebas_FRoja_Ventas_17.md) |
| **Cambio previo a esta ejecución** | La implementación del paso 8, aprobada por el autor: la orden de pago (`OrdenPago`, migración `ventas.0003_orden_pago`), el registro con lo cobrado, la devolución del stock y de los lotes, el vencimiento sin depender de Celery, la tarea programada, la firma del webhook, las vistas del cobro y la ventana con el QR simulado. En inventario, la baja bloquea el producto, lee el stock de la base y controla los cobros pendientes; la baja, el fraccionado y el listado vencen antes las órdenes. En descuentos, `devolver_unidades_a_lotes` y la carga de lotes vence antes las órdenes. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1868** |
| Pasaron (`.`) | **1862** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Cobertura de `apps/ventas/views/cobro.py` y `apps/ventas/views/registro.py`: **100 %**.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-691 (ajustado) | 1 | PASÓ |
| CP-698 (ajustado) | 5 | PASARON |
| CP-713 | 1 | PASÓ |
| CP-714 | 5 | PASARON |
| CP-715 | 5 | PASARON |
| CP-716 | 1 | PASÓ |
| CP-717 | 2 | PASARON |
| CP-718 | 1 | PASÓ |
| CP-719 | 1 | PASÓ |
| CP-720 | 4 | PASARON |
| CP-721 | 2 | PASARON |
| CP-722 | 1 | PASÓ |
| CP-723 | 1 | PASÓ |
| CP-724 | 2 | PASARON |
| CP-725 | 2 | PASARON |
| CP-726 | 5 | PASARON |
| CP-727 | 1 | PASÓ |
| CP-728 | 2 | PASARON |
| CP-729 | 1 | PASÓ |
| CP-730 | 2 | PASARON |
| CP-731 | 2 | PASARON |
| CP-732 | 2 | PASARON |
| CP-733 | 1 | PASÓ |
| CP-734 | 1 | PASÓ |
| CP-735 | 2 | PASARON |
| CP-736 | 2 | PASARON |
| CP-737 | 1 | PASÓ |
| CP-738 | 1 | PASÓ |
| CP-739 | 1 | PASÓ |
| CP-740 | 1 | PASÓ |
| CP-741 | 1 | PASÓ |
| CP-742 | 1 | PASÓ |
| CP-743 | 3 | PASARON |
| CP-744 | 1 | PASÓ |
| CP-745 | 2 | PASARON |
| CP-746 | 1 | PASÓ |
| CP-747 | 1 | PASÓ |
| CP-748 | 2 | PASARON |
| CP-749 | 1 | PASÓ |
| CP-750 | 3 | PASARON |
| CP-751 | 1 | PASÓ |
| CP-752 | 3 | PASARON |
| CP-753 | 5 | PASARON |
| CP-754 | 1 | PASÓ |
| CP-755 | 7 | PASARON |
| CP-756 | 3 | PASARON |
| CP-757 | 2 | PASARON |
| CP-758 | 2 | PASARON |

**Total: 99 ejecuciones**, las mismas 99 de la fase roja 17, que ahora pasan todas.

**Interpretación.** Los casos nuevos y los ajustados pasan, y el resto del proyecto sigue pasando (antes eran 1769; las 93 ejecuciones nuevas suman 1862). Las 6 omitidas son las mismas de las ejecuciones anteriores.

## 3. Una falla que existía antes y encontró CP-736

`dar_baja` guardaba el producto con el stock que tenía en memoria, leído antes de empezar. Si otra operación cambiaba el stock entre esa lectura y la baja (una venta, o una orden de Mercado Pago vencida que devuelve sus unidades), la baja lo pisaba con el valor viejo. Ahora la baja bloquea el producto y su fraccionado y lee el stock desde la base antes de guardar, como ya lo hacía el fraccionado.

## 4. Base de datos de desarrollo

Migrada con `ventas.0003_orden_pago` el 29/10/2026, con el respaldo previo `GamaGestion/respaldos/gamagestion_antes_orden_pago_20261029.dump`.
