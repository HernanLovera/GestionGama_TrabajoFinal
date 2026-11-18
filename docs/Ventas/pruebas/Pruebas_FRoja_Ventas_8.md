# Pruebas — Fase roja 8 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: historial de descuentos al registrar la venta (paso 3) |
| **Pruebas** | `apps/ventas/tests/test_registro.py`, clase `TestHistorialDeDescuentos` (CP-637 a CP-643) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-343, D-344, sección 11) |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_4.md](Pruebas_FVerde_Ventas_4.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

Registrar la venta todavía no registra el historial de descuentos (CU-100). El autor decidió que lo haga un método de clase del historial, `HistorialDescuento.registrar_entrada_desc(venta, items)`, llamado desde `Venta.registrar` en la misma transacción, con la fecha y hora de la venta (D-343).

## 2. Ejecución

`pytest apps/ventas/tests/test_registro.py`, con el código actual.

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **8** (7 CP) |
| Fallaron | **7** |
| Pasaron | **1** (CP-643 paso 1) |
| Casos anteriores del archivo | 51, todos pasan |

| CP | Resultado | Por qué falla |
|---|---|---|
| CP-637 | Falla | No se registra ninguna entrada. |
| CP-638 | Falla | No se registra ninguna entrada. |
| CP-639 | Falla | La venta con un item con descuento no tiene su entrada. |
| CP-640 | Falla | No se registra ninguna entrada. |
| CP-641 | Falla | No hay una entrada para comparar. |
| CP-642 | Falla | `HistorialDescuento` no tiene `registrar_entrada_desc`: no se puede simular su falla. |
| CP-643 paso 1 | Pasa | Ver abajo. |
| CP-643 paso 2 | Falla | No está la entrada de la venta de 39 unidades. |

CP-643 paso 1 verifica que una venta rechazada no deje entradas: hoy pasa porque no se registra ninguna. Tiene sentido después de implementar, cuando las ventas registradas sí dejan entradas.

Ninguna prueba falla por un error de las pruebas.
