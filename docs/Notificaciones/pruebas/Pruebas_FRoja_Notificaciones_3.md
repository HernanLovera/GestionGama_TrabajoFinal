# Pruebas — Fase roja 3 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 3, a quién le llega cada notificación (D-1255 a D-1261) |
| **Pruebas** | CP-2220 a CP-2227 (`apps/notificaciones/tests/test_destinatarios.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Notificaciones_2.md](Pruebas_FVerde_Notificaciones_2.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_notificaciones_destinatarios.md](PRUEBAS_notificaciones_destinatarios.md)), con la tabla de destinatarios, y las filas de RNF-10 y CU-117 en la sección 1.14 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 1119 a 1130, 23/11/2026). Las pruebas, aprobadas con sus nombres (respuesta 1131). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto: `pytest apps/notificaciones`, creando la base de prueba; y, para verificar el resto del módulo, lo mismo sin `test_destinatarios.py`. Los hooks pasan.

## 2. Resumen

- **Las pruebas nuevas no cargan:** `ModuleNotFoundError: No module named 'apps.notificaciones.destinatarios'`. Todavía no existen la tabla ni la función de los destinatarios.
- **El resto del módulo pasa:** 23 pruebas (el modelo y el panel), sin cambios.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2220 a CP-2227 | no carga | La prueba importa `REGLAS` y `destinatarios` de `apps.notificaciones.destinatarios`, que no existe. |
| CP-2200 a CP-2219 (23 pruebas) | pasan | El modelo y el panel, sin cambios. |
