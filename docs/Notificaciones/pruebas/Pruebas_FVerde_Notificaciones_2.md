# Pruebas — Fase verde 2 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 2, el panel (D-1244 a D-1254) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2205 a CP-2219 (`apps/notificaciones/tests/test_panel.py`) |
| **Documentos de pruebas** | [PRUEBAS_notificaciones_panel.md](PRUEBAS_notificaciones_panel.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Notificaciones_2.md](Pruebas_FRoja_Notificaciones_2.md) |
| **Implementación** | [IMPL-211](../implementaciones/IMPL-211_panel_de_notificaciones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor con sus nombres nuevos (respuesta 1114); en `config/settings/base.py`, el middleware de sesiones reemplazado por `apps.comun.middleware.SesionMiddleware`, cambio que hizo el autor (respuestas 1108 y 1115). En el comentario de `test_panel.py`, el punto pasó a ser el atributo del punto que está dentro del botón (aprobado con el código, 1114). Después de la mutación (respuestas 1116 a 1118): se quitó un control redundante del filtro, se agregó CP-2219 y CP-2218 verifica la condición de cada consulta. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/notificaciones apps/roles apps/usuarios` y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas`.

- **Con la implementación aprobada (1114):** 4123 pasan (2266 y 1857), ninguna falla y ninguna omitida. Pasan las 14 pruebas que fallaban en la fase roja.
- **Con los cambios de la mutación (1116 a 1118):** **4124 pasan (2267 y 1857), ninguna falla y ninguna omitida.** La prueba nueva es la de CP-2219.

Las pruebas de las sesiones de los otros módulos (vencimiento, aviso de sesiones vencidas, inicio y cierre de sesión) siguen pasando con el middleware nuevo. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios (el paso no tiene migración).

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2205 a CP-2219 (15 pruebas) | pasan |
| CP-2200 a CP-2204 (el modelo, 8 pruebas) | pasan, sin cambios |
