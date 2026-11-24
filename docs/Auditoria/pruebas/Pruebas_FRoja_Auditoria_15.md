# Pruebas — Fase roja 15 (TDD) — Auditoría (con la pantalla de carga de notificaciones)

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Auditoría: los datos sueltos de una instancia (D-1282) y las formas reales en sus pruebas (respuestas 1187 y 1190). Notificaciones: los pedidos del panel no ocultan la pantalla de carga (D-1281). |
| **Pruebas** | CP-2246 (`apps/auditoria/tests/test_vistas_logs.py`), CP-2247 y CP-2172 (`test_reporte_pdf.py`), CP-2042, CP-2044 (`test_models.py`) y CP-2053 (`test_registro.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_14.md](Pruebas_FVerde_Auditoria_14.md) |
| **Cambios en el proyecto** | Los documentos aprobados por el autor (respuestas 1181 a 1188 y 1190, 24/11/2026): D-1281 en `docs/Notificaciones/pruebas/PRUEBAS_notificaciones_panel.md`; D-1282 y CP-2246 en [PRUEBAS_auditoria_pantalla_logs.md](PRUEBAS_auditoria_pantalla_logs.md); CP-2247 y CP-2172 en [PRUEBAS_auditoria_reporte_pdf.md](PRUEBAS_auditoria_reporte_pdf.md); CP-2042 y CP-2044 en [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md); CP-2053 en [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md). Las pruebas, aprobadas con sus nombres (respuestas 1189 y 1190). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba, a pedido del autor solo las pruebas que cubren el cambio: `pytest apps/auditoria apps/notificaciones/tests/test_panel.py`. Los hooks pasan.

## 2. Resumen

- **3 fallan y 105 pasan.** Fallan las tres que muestran un log de la fórmula con su forma real (con el dato suelto de los productos recalculados): la ventana del log y el reporte todavía no saben mostrarlo.
- Las pruebas corregidas con las formas reales (CP-2042, CP-2044 y CP-2053) pasan: lo que verifican no cambió.
- D-1281 (la pantalla de carga) no tiene prueba automática: las pruebas no ejecutan el JavaScript de la página.

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-2246 | falla | La ventana del log de la fórmula da error (`TypeError: 'int' object is not iterable`). |
| CP-2247 | falla | El detalle del log de la fórmula en el reporte da error (`'int' object has no attribute 'items'`). |
| CP-2172 | falla | Ídem, con el log 132 ya con su forma real. |
| CP-2042, CP-2044, CP-2053 | pasan | Con las formas reales, sin cambios en lo que verifican. |
| El resto de auditoría y el panel | pasan | Sin cambios. |
