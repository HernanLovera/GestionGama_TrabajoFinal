# Pruebas — Fase roja 42 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | La reserva pasiva, paso 3: fraccionar con paquetes reservados (inventario) |
| **Pruebas** | `apps/ventas/tests/test_reserva_pasiva.py` (CP-1681 a CP-1685, de los documentos de inventario) y `apps/ventas/tests/test_cancelacion_automatica.py` (CP-952, paso 3) |
| **Documentos de pruebas** | [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (D-941, sección 30), [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) (D-942, sección 28), [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (CP-952) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_41.md](Pruebas_FRoja_Ventas_41.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (respuestas 324 a 330, 17/11/2026). |

---

## 1. Ejecución

En el proyecto, las pruebas del paso 3 y el resto de `test_reserva_pasiva.py`: **21 pruebas; 7 fallan y 14 pasan** (las 13 de los pasos anteriores y CP-1681 paso 1).

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| CP-1681 paso 2, CP-952 paso 3 | 2 | `fraccionar` controla contra el stock, sin restar lo reservado: no rechaza. |
| CP-1682 | 1 | `fraccionar` no cancela antes las reservas vencidas. |
| CP-1683 | 1 | El recuadro muestra los paquetes en stock, sin restar lo reservado. |
| CP-1684 (plural y singular) | 2 | El formulario no rechaza la cantidad (pide la confirmación). |
| CP-1685 | 1 | La ventana se abre aunque todos los paquetes estén reservados. |

Todas fallan por lo que falta implementar.

## 3. La que pasa

**CP-1681, paso 1** (fraccionar 10 de 12 con 2 reservadas): ya se podía, porque no supera el stock. Se escribió para que la implementación lo mantenga.
