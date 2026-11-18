# Pruebas — Fase roja 18 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 29/10/2026 |
| **Módulo** | Gestión de ventas: el cobro con Mercado Pago con la pasarela simulada (paso 8) |
| **Pruebas** | `apps/ventas/tests/test_orden_pago.py`: CP-759 (`TestCrearLaOrden::test_sin_comentario`) y CP-760 (`TestCancelarYVenderSimultaneos`), nuevos; `apps/ventas/tests/test_vistas_cobro.py`: CP-742 (prueba y resultado esperado ajustados) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (secciones 15 y 17); [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (sección 8) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_14.md](Pruebas_Mutacion_Ventas_14.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la mutación 14 sobrevivieron siete mutaciones que mostraron huecos de las pruebas:

- **CP-759 (O06).** D-366 dice que el comentario vacío de la orden se guarda nulo, pero ninguna prueba creaba una orden sin comentario.
- **CP-760 (O19).** `terminar` bloquea los productos antes de devolver el stock. Sin ese bloqueo, una venta simultánea del mismo producto se pierde, y ninguna prueba combinaba una cancelación con una venta.
- **CP-742 (R04, T04, T06, T08 y T09).** El resultado esperado no mencionaba el subtotal y los descuentos de la ventana ni qué envía cada botón. Además, la prueba buscaba la clave de la orden y el total en toda la página, en vez de en la consulta del estado y en el recuadro del QR.

## 2. Ejecución

La implementación ya está aplicada. Por eso las pruebas se corrieron en copias del proyecto, primero con el código correcto y después rompiendo, uno por vez, el camino que cubre cada una (la misma mutación que sobrevivía).

| Prueba | Código correcto | Con el camino roto |
|---|---|---|
| CP-759: el comentario vacío se guarda vacío y no nulo (O06) | Pasa | **Falla** |
| CP-760: `terminar` no bloquea los productos (O19) | Pasa | **Falla**: TOR001 queda con 40 en lugar de 37, porque se pierde la venta de 3 unidades |
| CP-742: la ventana del cobro muestra los descuentos en 0 (R04) | Pasa | **Falla** |
| CP-742: la consulta del estado no envía la clave (T04) | Pasa | **Falla** |
| CP-742: el recuadro del QR sin el total (T06) | Pasa | **Falla** |
| CP-742: &quot;Simular pago aprobado&quot; envía rechazado (T08) | Pasa | **Falla** |
| CP-742: &quot;Cancelar el cobro&quot; no envía la clave (T09) | Pasa | **Falla** |

Cada prueba detecta el camino que cubre y no falla por un error propio. O22, la mutación equivalente, sigue sin detectarse, como se esperaba.
