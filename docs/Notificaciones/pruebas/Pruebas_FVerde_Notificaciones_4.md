# Pruebas — Fase verde 4 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 4, el registro de las notificaciones (D-1262 a D-1269) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2228 a CP-2238 (`apps/notificaciones/tests/test_registro.py`) y de las pruebas de otros módulos sin `solo_gerente` |
| **Documentos de pruebas** | [PRUEBAS_notificaciones_registro.md](PRUEBAS_notificaciones_registro.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Notificaciones_4.md](Pruebas_FRoja_Notificaciones_4.md) |
| **Implementación** | [IMPL-213](../implementaciones/IMPL-213_registro_de_las_notificaciones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor con sus nombres nuevos (respuesta 1145): el receptor (`apps/notificaciones/receptores.py`), su carga al arrancar (`apps.py`), el disparador del botón del panel y `solo_gerente` quitado de los 16 anuncios. Después de la mutación (respuestas 1146 a 1148): CP-2238 nuevo, CP-2232 con la espera de la transacción y CP-2231 sin errores en el registro, con sus decisiones (D-1263, D-1264). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/notificaciones apps/roles apps/usuarios` y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas`.

- **Con la implementación aprobada (1145):** 2296 y 1857 pasan, ninguna falla y ninguna omitida.
- **Con los cambios de la mutación (1146 a 1148),** que solo tocan las pruebas de notificaciones (en la primera parte): la primera parte de nuevo, **2297 pasan** (la nueva es CP-2238).

**Total con el estado final: 4154 pasan, ninguna falla y ninguna omitida.** Pasan las 18 pruebas que fallaban en la fase roja. Que cada operación de cualquier módulo cree ahora su notificación no afectó a ninguna otra prueba (también se verificó antes con la suite completa en la copia del proyecto: 4153 pasan). Los hooks de pre-commit pasan; `manage.py check` no encuentra problemas; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2228 a CP-2238 (11 pruebas) | pasan |
| Las 9 de otros módulos que fallaban por `solo_gerente` | pasan |
| CP-2200 a CP-2227 (el modelo, el panel y los destinatarios) | pasan, sin cambios |
