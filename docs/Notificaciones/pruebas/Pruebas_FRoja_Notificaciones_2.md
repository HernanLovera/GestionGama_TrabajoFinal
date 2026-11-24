# Pruebas — Fase roja 2 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 2, el panel (D-1244 a D-1254) |
| **Pruebas** | CP-2205 a CP-2218 (`apps/notificaciones/tests/test_panel.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Notificaciones_1.md](Pruebas_FVerde_Notificaciones_1.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_notificaciones_panel.md](PRUEBAS_notificaciones_panel.md)) y las filas de CU-118 en la sección 1.14 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 1095 a 1112, 23/11/2026). Las pruebas, aprobadas con sus nombres (respuesta 1113). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto: `pytest apps/notificaciones`, creando la base de prueba. Los hooks pasan.

## 2. Resumen

- **14 fallan y 8 pasan.** Pasan las 8 del modelo (paso 1). Fallan las 14 del panel: todavía no existen sus direcciones, y el panel de la página es el de ejemplo.

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-2205 a CP-2217 (13 pruebas) | falla | `NoReverseMatch: 'notificaciones' is not a registered namespace`: no existen las direcciones `notificaciones:lista`, `notificaciones:abrir` ni `notificaciones:punto`. |
| CP-2218 | falla | El panel de la página es el de ejemplo: sus pestañas dicen &quot;Todos&quot;, &quot;Leidos&quot; y &quot;No leidos&quot;. |
| CP-2200 a CP-2204 (8 pruebas) | pasan | El modelo, sin cambios. |
