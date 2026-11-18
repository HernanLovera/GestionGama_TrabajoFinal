# Pruebas — Fase verde 36 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | La reserva pasiva, paso 3: fraccionar con paquetes reservados (inventario) |
| **Pruebas** | `apps/ventas/tests/test_reserva_pasiva.py` (CP-1681 a CP-1685) y `apps/ventas/tests/test_cancelacion_automatica.py` (CP-952, paso 3) |
| **Documentos de pruebas** | [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (D-941, sección 30), [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) (D-942, sección 28), [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (CP-952) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_42.md](Pruebas_FRoja_Ventas_42.md) |
| **Implementación** | [IMPL-163](../implementaciones/IMPL-163_reserva_pasiva_paso3.md) |
| **Cambios en el proyecto** | La implementación (respuesta 331) y, después de la mutación, el paso 3 de CP-1683 y el mínimo 0 quitado del formulario (respuestas 332 y 333), 17/11/2026. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa: **3323 pasan, 0 fallan y 7 omitidas.** Pasan las 7 pruebas que fallaban en la fase roja, entre ellas CP-952 (paso 3), que fallaba desde el paso 2. Los hooks de pre-commit pasan; no hay migraciones pendientes.

Después de los cambios de la mutación (respuestas 332 y 333): `test_reserva_pasiva.py` y `test_cancelacion_automatica.py`, **49 pasan**; las pruebas de fraccionar de inventario, **194 pasan y 1 omitida.** Los hooks pasan.

## 2. Lo que cambió desde la fase roja

- Las 7 pruebas que fallaban pasan; ningún otro caso tuvo que cambiar.
- CP-1683 tiene un paso 3, agregado por la mutación (respuesta 332).
