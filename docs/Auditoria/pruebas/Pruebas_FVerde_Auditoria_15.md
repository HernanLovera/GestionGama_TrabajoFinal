# Pruebas — Fase verde 15 (TDD) — Auditoría (con la pantalla de carga de notificaciones)

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Auditoría: los datos sueltos de una instancia (D-1282) y las formas reales en sus pruebas. Notificaciones: los pedidos del panel no ocultan la pantalla de carga (D-1281). |
| **Pruebas** | Las de auditoría y notificaciones; detalle de CP-2246, CP-2247, CP-2172, CP-2042, CP-2044 y CP-2053 |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_15.md](Pruebas_FRoja_Auditoria_15.md) |
| **Implementación** | [IMPL-217](../implementaciones/IMPL-217_datos_sueltos_y_pantalla_de_carga.md) |
| **Cambios en el proyecto** | El código, aprobado por el autor con sus nombres nuevos (respuesta 1191): `apps/auditoria/presentacion.py`, `apps/auditoria/reporte.py` y `static/js/cargando.js`. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba, a pedido del autor solo las pruebas de los módulos que cambian: `pytest apps/auditoria apps/notificaciones`. `manage.py check` no encuentra problemas; los hooks pasan.

**153 pasan, ninguna falla y ninguna omitida.** Pasan las 3 que fallaban en la fase roja. Además, con los tres logs reales de la fórmula de la base de desarrollo (14, 15 y 16; solo leyéndolos), la ventana se arma y el reporte muestra &quot;Fórmula: Ganancia (%): 110 → 103&quot; y &quot;Datos de la operación: Productos recalculados: 1492&quot;.

D-1281 (la pantalla de carga) no tiene prueba automática: la verifica el autor, modificando la fórmula de cálculo.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2246 (la ventana de un log de la fórmula) | pasa |
| CP-2247 (un log de la fórmula en el reporte) | pasa |
| CP-2172 (con el log de la fórmula en su forma real) | pasa |
| CP-2042, CP-2044, CP-2053 (con las formas reales) | pasan |
| El resto de auditoría y notificaciones | pasan, sin cambios |
