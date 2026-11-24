# Pruebas — Fase verde 3 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 3, a quién le llega cada notificación (D-1255 a D-1261) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2220 a CP-2227 (`apps/notificaciones/tests/test_destinatarios.py`) |
| **Documentos de pruebas** | [PRUEBAS_notificaciones_destinatarios.md](PRUEBAS_notificaciones_destinatarios.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Notificaciones_3.md](Pruebas_FRoja_Notificaciones_3.md) |
| **Implementación** | [IMPL-212](../implementaciones/IMPL-212_destinatarios_de_las_notificaciones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor con sus nombres nuevos (respuesta 1132): `apps/notificaciones/destinatarios.py`, con la tabla de destinatarios y la función que los decide. Después de la mutación, el filtro redundante de los usuarios dados de baja se quitó (respuesta 1133). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una, con el código final (después de la respuesta 1133): `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/notificaciones apps/roles apps/usuarios` (2286 pasan) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4143 pasan, ninguna falla y ninguna omitida.** Pasan las 19 pruebas que no cargaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

Una corrida anterior, con el filtro de los dados de baja todavía en el código, se detuvo al aprobarse la respuesta 1133 (iba en el 97 % de la primera parte, sin fallas), para que el registro quede con una sola versión del código.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2220 a CP-2223 (las reglas) | pasan |
| CP-2224 (5 operaciones) | pasan |
| CP-2225 (4 fallas) | pasan |
| CP-2226 (5 casos) | pasan |
| CP-2227 (la cobertura: 87 operaciones) | pasa |
| CP-2200 a CP-2219 (el modelo y el panel) | pasan, sin cambios |
