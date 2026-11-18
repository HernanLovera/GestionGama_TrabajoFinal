# Pruebas — Fase verde 35 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de ventas: la reserva pasiva, paso 2 (la venta común con unidades reservadas) |
| **Pruebas** | `apps/ventas/tests/test_reserva_pasiva.py` (CP-1669 a CP-1680) y los casos de las reservas que cambiaron (CP-950, CP-953, CP-964, CP-983, CP-1008) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-936 a D-938, sección 26), [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) (D-939, sección 33), [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (D-940, sección 29) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_41.md](Pruebas_FRoja_Ventas_41.md) |
| **Implementación** | [IMPL-162](../implementaciones/IMPL-162_reserva_pasiva_paso2.md) |
| **Cambios en el proyecto** | La implementación y los resultados esperados que cambian, aprobados por el autor (respuestas 319 a 321, 17/11/2026). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa: **3312 pasan, 1 falla y 7 omitidas.** Falla **CP-952** (fraccionar la bolsa reservada de CEM001), que se corrige en el paso 3, junto con el fraccionamiento (respuesta 319 e). Los hooks de pre-commit pasan; no hay migraciones pendientes.

Después, los casos agregados por la mutación (CP-1678 a CP-1680, respuesta 321): `test_reserva_pasiva.py` entero, **13 pasan.**

## 2. Lo que cambió desde la fase roja

- Las 9 pruebas que fallaban pasan.
- Al correr la suite, 6 casos de las reservas esperaban lo de antes de la reserva pasiva. El autor aprobó sus nuevos resultados esperados (respuesta 319):
  - **CP-950:** una venta ya no termina un lote reservado; las reservas siguen pendientes.
  - **CP-953:** la orden de Mercado Pago aparta lo libre y, al aprobarse, no cancela la reserva.
  - **CP-964:** el 13/11 las tres reservas ya vencieron: armar las cancela.
  - **CP-983 y CP-1008:** la reserva por plazo sale del lote no reservado que vence primero.
  - **CP-952:** queda para el paso 3.
