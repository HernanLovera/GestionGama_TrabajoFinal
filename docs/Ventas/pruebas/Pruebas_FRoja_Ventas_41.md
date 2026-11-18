# Pruebas — Fase roja 41 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de ventas: la reserva pasiva, paso 2 (la venta común con unidades reservadas) |
| **Pruebas** | `apps/ventas/tests/test_reserva_pasiva.py` (CP-1669 a CP-1675; CP-1676, del documento de descuentos; CP-1677, del de inventario) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-936 a D-938, sección 26), [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) (D-939, sección 33), [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (D-940, sección 29) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_40.md](Pruebas_FRoja_Ventas_40.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (respuestas 317 y 318, 17/11/2026). |

---

## 1. Ejecución

En el proyecto: **10 pruebas; 9 fallan y 1 pasa.**

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| CP-1669 a CP-1673 | 5 | `Venta.armar` controla contra la cantidad en stock, sin restar lo reservado: no rechaza lo que supera lo disponible. |
| CP-1674 | 1 | Lo mismo: a las 08:59 no rechaza la venta de 30 (y armar todavía no cancela las vencidas). |
| CP-1675 | 1 | El descuento por expiración alcanza a las 20 unidades (no resta lo reservado de los lotes). |
| CP-1676 | 1 | `repartir_en_descuentos` no resta lo reservado de los lotes. |
| CP-1677 (pasos 1 y 2) | 1 | `descontar_lotes` descuenta desde el primer lote, sin saltear lo reservado. |

## 3. La que pasa

**CP-1677, paso 3** (una reserva por plazo no ocupa lotes): es lo que el sistema ya hace, y la respuesta 315 lo mantiene. Se escribió para que la implementación no lo cambie.
