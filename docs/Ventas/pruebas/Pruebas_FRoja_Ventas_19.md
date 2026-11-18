# Pruebas — Fase roja 19 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9) |
| **Pruebas** | `apps/ventas/tests/test_vistas_anular.py` (CP-761 a CP-769) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-383 a D-388, sección 9) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_15.md](Pruebas_Mutacion_Ventas_15.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

La venta ya se puede anular en el modelo (paso 4, D-346 a D-348), pero no desde la pantalla. El autor aprobó:
- el permiso `ventas.anular_venta` (D-383);
- el botón rojo &quot;−&quot; en la columna &quot;Acciones&quot;, que aparece siempre (D-384);
- los controles al pedir la anulación (D-385);
- la ventana con los datos de la venta, su lista de productos y la columna &quot;Anular venta&quot; (D-386);
- la confirmación, sus errores, el mensaje de éxito y el anuncio (D-387);
- la seguridad: métodos, CSRF y ventas de Mercado Pago (D-388).

## 2. Ejecución

Se corrieron en el proyecto, sin ninguna implementación del paso 9.

| Dato | Valor |
|---|---|
| Ejecuciones | **19** (9 CP) |
| Fallaron | **19** |
| Pasaron | **0** |

| Pruebas | Ejecuciones | Fallan | Por qué |
|---|---|---|---|
| CP-761 (el botón en la lista) | 1 | 1 | La lista no tiene la columna &quot;Acciones&quot;. |
| CP-762 a CP-769 (la ventana, la anulación y el acceso) | 18 | 18 | La dirección `anular_venta` no existe. |

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar. Ninguna prueba falla por un error propio.
