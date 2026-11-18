# Pruebas — Fase roja 15 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: registrar una venta en efectivo (paso 7) |
| **Pruebas** | `apps/ventas/tests/test_registro.py`, clase `TestClaveDeCobro` (CP-685 a CP-688); `apps/ventas/tests/test_vistas_registro.py`, clase `TestRegistrarUnaVenta` (CP-689 a CP-708) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-359, sección 14); [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-360 a D-365, sección 7) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_11.md](Pruebas_Mutacion_Ventas_11.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. Además, la prueba y el texto de CP-660, que verificaban que &quot;Registrar venta&quot; no pidiera nada al servidor &quot;hasta el paso 7&quot; (D-353): ahora verifican que pida la ventana del registro. |

---

## 1. Motivo

El botón &quot;Registrar venta&quot; todavía no hace nada y la venta no tiene la clave de cobro. El autor aprobó la ventana del registro en efectivo (D-360 a D-365) y la clave de cobro como clave de idempotencia, para no registrar dos veces el mismo cobro (D-359).

## 2. Ejecución

`pytest apps/ventas/tests/test_registro.py::TestClaveDeCobro apps/ventas/tests/test_vistas_registro.py`, con el código actual.

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **36** (24 CP) |
| Fallaron | **36** |
| Pasaron | **0** |

| Pruebas | Fallan | Por qué |
|---|---|---|
| CP-685 a CP-688 (modelo) | 4 | `Venta.registrar` no recibe `clave_cobro` y la venta no tiene ese atributo. |
| CP-689 a CP-708 (pantalla) | 32 | Las direcciones del registro (`registrar_venta`, `agregar_producto`…) no existen. |

CP-660, con su prueba ajustada, también falla: el botón todavía no pide la ventana. Ninguna prueba falla por un error propio.
