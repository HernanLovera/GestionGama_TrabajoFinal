# Pruebas — Fase roja 6 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: pasos 7 y 8, el admin y el recorrido de CU-118 (D-1276 a D-1278) |
| **Pruebas** | CP-2244 (`apps/notificaciones/tests/test_admin.py`) y CP-2245 (`apps/notificaciones/tests/test_recorridos.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Notificaciones_5.md](Pruebas_FVerde_Notificaciones_5.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_notificaciones_admin_y_recorridos.md](PRUEBAS_notificaciones_admin_y_recorridos.md)) y la fila de CP-2245 en `Extras/Casos_recorrido_por_CU.md`, aprobados por el autor (respuestas 1162 a 1167, 23/11/2026). Las pruebas, aprobadas con sus nombres (respuesta 1168). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto: `pytest apps/notificaciones`, creando la base de prueba. Los hooks pasan.

## 2. Resumen

- **1 falla y 59 pasan.**
- Falla CP-2244: el admin de las notificaciones todavía no existe (`NoReverseMatch` para la lista de las notificaciones en el admin).
- Pasa CP-2245: el recorrido de CU-118 recorre el panel, que ya funciona desde el paso 2; confirma el caso de uso de principio a fin.

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-2244 | falla | El admin de las notificaciones no está registrado. |
| CP-2245 | pasa | El panel ya existe (IMPL-211). |
| CP-2200 a CP-2243 | pasan | Sin cambios. |
