# Pruebas — Mutación 40 — Ventas

| | |
|---|---|
| **Fecha** | 28/11/2026 |
| **Alcance** | La orden de pago que aparta de forma pasiva (D-1301 a D-1315): crear, aprobar, terminar y vencer la orden, las unidades en cobro, el mensaje de falta de stock, los lotes, el fraccionamiento, el reparto del descuento, el enlace, las vistas del cobro, el admin y las reglas de la base |
| **Pruebas** | Para cada mutante, los once archivos de pruebas de la orden: `test_orden_pago.py`, `test_orden_pasiva.py`, `test_cobro_reserva.py`, `test_reserva_pasiva.py`, `test_cancelacion_automatica.py`, `test_vistas_cobro.py`, `test_vistas_cobro_reserva.py` y `test_auditoria.py` de ventas, y `test_lotes.py`, `test_models.py` y `test_vistas_inventario.py` de inventario |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_39.md](Pruebas_FVerde_Ventas_39.md) |
| **Implementación** | [IMPL-223](../implementaciones/IMPL-223_orden_de_pago_pasiva.md) |
| **Método** | 33 mutantes, en una copia del proyecto igual a él: cada uno cambia una regla, se corren las pruebas (hasta la primera falla) y se restaura. Sin mutantes no falla ninguna (649 pasan). Los de la migración se corren creando la base de prueba. |

---

## 1. Resultado

**Los 33 mutantes, detectados: 30 en la primera corrida; K01 y AD1 al repetirlos corregidos, y A07 con el caso nuevo CP-2295 (respuesta 1272).**

| Mutante | Qué cambia | Dónde | Primera corrida | Después |
|---|---|---|---|---|
| C01 | crear descuenta el stock | `ventas/models.py` | Detectado por CP-713 | — |
| C02 | crear no guarda los lotes | `ventas/models.py` | Detectado por CP-713 | — |
| C03 | crear usa lo ocupado de los lotes | `ventas/models.py` | Detectado por CP-2285 | — |
| C04 | crear toma los lotes desde el último | `ventas/models.py` | Detectado por CP-727 | — |
| S01 | en cobro cuenta las órdenes terminadas | `ventas/servicios.py` | Detectado por CP-718 | — |
| S02 | en cobro por lote cuenta las órdenes terminadas | `ventas/servicios.py` | Detectado por CP-725 | — |
| S03 | la reserva con cobro no cuenta pasadas las 48 horas | `ventas/servicios.py` | Detectado por CP-990 | — |
| S04 | producto en cobro pendiente siempre falso | `ventas/servicios.py` | Detectado por CP-733 | — |
| M01 | armar no resta lo que está en cobro | `ventas/models.py` | Detectado por CP-2286 | — |
| M02 | el mensaje dice siempre un cobro | `ventas/models.py` | Detectado por CP-2286 | — |
| M03 | el mensaje con reservas y cobros sin la coma | `ventas/models.py` | Detectado por CP-2286 | — |
| A01 | aprobar no controla el stock | `ventas/models.py` | Detectado por CP-727 | — |
| A02 | aprobar no descuenta el stock | `ventas/models.py` | Detectado por CP-716 | — |
| A03 | aprobar no descuenta los lotes apartados | `ventas/models.py` | Detectado por CP-718 | — |
| A04 | aprobar descuenta toda la cantidad sin lote | `ventas/models.py` | Detectado por CP-718 | — |
| A05 | aprobar la de una reserva no descuenta | `ventas/models.py` | Detectado por CP-994 | — |
| A06 | controlar el stock no mira los lotes | `ventas/models.py` | Detectado por CP-727 | — |
| A07 | controlar el stock no mira los productos | `ventas/models.py` | Sobrevive | Detectado por CP-2295 (caso nuevo, respuesta 1272) |
| K01 | lo cargado no suma los items del producto | `ventas/models.py` | No se aplicó | Detectado por CP-2288 (el texto del primer intento aparecía dos veces) |
| V01 | el webhook responde 200 sin stock | `ventas/views/cobro.py` | Detectado por CP-2293 | — |
| V02 | la simulación no muestra el error de stock | `ventas/views/cobro.py` | Detectado por CP-2293 | — |
| V03 | la falta de stock no se anuncia | `ventas/views/cobro.py` | Detectado por CP-2293 | — |
| V04 | volver a la carga sin lo cargado | `ventas/views/cobro.py` | Detectado por CP-2292 | — |
| I01 | descontar los lotes no saltea lo que está en cobro | `inventario/models.py` | Detectado por CP-718 | — |
| I02 | fraccionar no resta lo que está en cobro | `inventario/models.py` | Detectado por CP-2290 | — |
| I03 | la ventana de fraccionar no resta lo que está en cobro | `inventario/forms.py` | Detectado por CP-2294 | — |
| I04 | el error de fraccionar sin la coma | `inventario/forms.py` | Detectado por CP-2294 | — |
| I05 | la ventana de fraccionar dice siempre un cobro | `inventario/forms.py` | Detectado por CP-2294 | — |
| D01 | el reparto no resta lo que está en cobro | `descuentos/servicios.py` | Detectado por CP-2287 | — |
| L01 | el enlace no resta lo que está en cobro | `clientes/models.py` | Detectado por CP-2289 | — |
| AD1 | el admin no muestra los lotes | `ventas/admin.py` | Sobrevive | Detectado por CP-2291 (el primer intento no cambiaba nada) |
| B01 | la base admite un lote repetido en el item | `ventas/migrations/0008_orden_pasiva.py` | Detectado por CP-2284 | — |
| B02 | la base admite un lote sin unidades | `ventas/migrations/0008_orden_pasiva.py` | Detectado por CP-2284 | — |

## 2. Lo que se hizo con los que no se detectaron

- **K01 y AD1, mal escritos:** el texto de K01 aparecía dos veces en el archivo (la misma suma está en otra función), así que no se aplicó; el de AD1 no cambiaba el resultado. Corregidos, los dos se detectan.
- **A07:** si aprobar no controla el stock de cada producto, ninguna prueba lo notaba: el único caso de falta de stock (CP-727) es el de un lote apartado que vence, que lo frena el control del lote. El control del producto actúa cuando la orden cobra unidades sin descuento de un producto con lotes y un lote vence mientras se espera el pago. Se agregó el caso CP-2295 «Aprobar sin el stock del producto» (respuesta 1272), con su prueba en `test_orden_pasiva.py`; con él, A07 se detecta. En el proyecto, las 68 pruebas de la orden pasan y los hooks también.
