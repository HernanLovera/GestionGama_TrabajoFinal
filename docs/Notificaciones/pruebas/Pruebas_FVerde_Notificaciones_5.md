# Pruebas — Fase verde 5 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: pasos 5 y 6, los avisos de los casos de uso y la limpieza de las notificaciones (D-1270 a D-1275) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2239 a CP-2243 |
| **Documentos de pruebas** | [PRUEBAS_notificaciones_avisos_y_limpieza.md](PRUEBAS_notificaciones_avisos_y_limpieza.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Notificaciones_5.md](Pruebas_FRoja_Notificaciones_5.md) |
| **Implementación** | [IMPL-214](../implementaciones/IMPL-214_avisos_y_limpieza_de_las_notificaciones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 1160): la tarea de la limpieza (`apps/notificaciones/tasks.py`), las dos reglas de la tabla y el usuario en el aviso de los correos de la consulta (`apps/proveedores/tasks.py`). En `config/settings/base.py`, la programación de la tarea, que agregó el autor (respuesta 1161; verificado igual a la de la copia). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/notificaciones apps/roles apps/usuarios` (2302 pasan) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4159 pasan, ninguna falla y ninguna omitida.** Pasan las 4 pruebas que fallaban en la fase roja y las 3 de la limpieza, que no cargaban. Los hooks de pre-commit pasan; `manage.py check` no encuentra problemas; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2239 (CP-1616 y dos pasos en la tabla) | pasa |
| CP-2240 | pasa |
| CP-2241 a CP-2243 | pasan |
| CP-2227 (la cobertura, con la tabla cambiada) | pasa |
| CP-2200 a CP-2238 (el resto del módulo) | pasan, sin cambios |
