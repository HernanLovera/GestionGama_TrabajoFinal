# Pruebas — Fase verde 39 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/11/2026 |
| **Módulo** | Gestión de ventas (con inventario, descuentos, clientes y auditoría): la orden de pago que aparta de forma pasiva (D-1301 a D-1315) |
| **Pruebas** | Todas las del proyecto; detalle de las de [Pruebas_FRoja_Ventas_45.md](Pruebas_FRoja_Ventas_45.md) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md), [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md), [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md), [PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md) y [PRUEBAS_auditoria_ventas_clientes.md](../../Auditoria/pruebas/PRUEBAS_auditoria_ventas_clientes.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_45.md](Pruebas_FRoja_Ventas_45.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuestas 1269 a 1271, 28/11/2026): `OrdenPago` sin lo cargado, los items ni los lotes en JSON, y las tablas `ItemOrdenPago` y `LoteOrdenPago`; crear, aprobar, terminar y vencer la orden; las unidades en cobro (`apps/ventas/servicios.py`); el mensaje de falta de stock; descontar los lotes, fraccionar y su ventana (inventario); el reparto del descuento (descuentos); el enlace de la promoción (clientes); las vistas del cobro, el log de la venta y el admin. Se quitan `devolver_a_lotes` y `lotes_apartados`. La migración `apps/ventas/migrations/0008_orden_pasiva.py`, aplicada en la base local con la autorización del autor, después de respaldarla (`respaldos/gamagestion_antes_orden_pasiva_20261128.dump`); la base no tenía órdenes de pago. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios apps/notificaciones` (2344 pasan) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1881 pasan).

**4225 pasan, ninguna falla y ninguna omitida.** Los hooks de pre-commit pasan sin cambiar ningún archivo; `check` no encuentra problemas y `makemigrations --check` no encuentra cambios.

## 2. Lo que pasó antes, en la copia

La implementación se probó primero en una copia del proyecto:

- **Tres pruebas mal armadas, corregidas:**
  - CP-2284 (paso 3) usaba 0,01 unidad de TOR001, que se vende por unidades: la cantidad mínima pasa a CEM001F y el porcentaje máximo, a una unidad de TOR001.
  - CP-2291 contaba como editables los campos ocultos que el admin agrega a la lista de items.
  - CP-2292 buscaba los renglones sin el código del producto, que la ventana muestra.
- **Tres casos que no se habían cambiado en la documentación**, corregidos con la aprobación del autor (respuesta 1269):
  - CP-760: cancelar una orden ya no espera a una venta en curso, porque no bloquea los productos (D-1308).
  - CP-1697 (en el documento del modelo de clientes): la orden de una reserva no baja el stock, que sigue en 12 (D-1304).
  - CP-2284, paso 3: la redacción del paso, por la corrección de la prueba.
- Una prueba de usuarios (el correo del registro) falló una vez en la copia por el segundo de la firma del enlace; sola, y en la suite del proyecto, pasa.

## 3. Detalle

| Pruebas | Resultado |
|---|---|
| CP-2284 a CP-2294 (`test_orden_pasiva.py`) | pasan |
| CP-713 a CP-733 y CP-760 (`test_orden_pago.py`) | pasan |
| Las adaptadas de la reserva, las pantallas, la auditoría y el inventario (CP-990, CP-992, CP-994, CP-995, CP-1008, CP-1662, CP-1673, CP-1697, CP-742 a CP-756, CP-1000 a CP-1004, CP-2081, CP-508, CP-735 a CP-737, CP-740, CP-1315 y CP-1316) | pasan |
| Las demás del proyecto | pasan |
