# Pruebas — Fase roja 7 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Notificaciones: la ventana sin la línea de las demás ventanas (D-1279) y el panel sin la pantalla de carga (D-1280) |
| **Pruebas** | CP-2209, CP-2211 y CP-2218 (`apps/notificaciones/tests/test_panel.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Notificaciones_6.md](Pruebas_FVerde_Notificaciones_6.md) |
| **Cambios en el proyecto** | D-1279 y D-1280 en [PRUEBAS_notificaciones_panel.md](PRUEBAS_notificaciones_panel.md), con los resultados esperados de CP-2209, CP-2211 y CP-2218, aprobados por el autor (respuestas 1174 a 1177, 24/11/2026). Las pruebas cambiadas, aprobadas con sus dos ayudas nuevas (respuesta 1178). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto: `pytest apps/notificaciones/tests/test_panel.py`, creando la base de prueba (a pedido del autor, solo las pruebas que cubren el cambio). Los hooks pasan.

## 2. Resumen

- **3 fallan y 12 pasan.** Fallan las tres que verifican que el panel no muestre la pantalla de carga: todavía no llevan la marca que la evita. D-1279 (la línea de la ventana) es solo de estilo y no tiene prueba automática.

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-2209 | falla | El botón &quot;Ver más&quot; no lleva la marca. |
| CP-2211 | falla | Las notificaciones de la lista no llevan la marca. |
| CP-2218 | falla | Las pestañas y la lista del panel no llevan la marca. |
| Las demás del panel | pasan | Sin cambios. |
