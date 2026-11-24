# Pruebas — Fase verde 6 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: pasos 7 y 8, el admin y el recorrido de CU-118 (D-1276 a D-1278) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2244 y CP-2245 |
| **Documentos de pruebas** | [PRUEBAS_notificaciones_admin_y_recorridos.md](PRUEBAS_notificaciones_admin_y_recorridos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Notificaciones_6.md](Pruebas_FRoja_Notificaciones_6.md) |
| **Implementación** | [IMPL-215](../implementaciones/IMPL-215_admin_y_recorrido_de_las_notificaciones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 1169): `apps/notificaciones/admin.py`. Después de la mutación, CP-2244 verifica también los filtros del costado y la columna del canal (respuestas 1171 a 1173). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/notificaciones apps/roles apps/usuarios` y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas`.

- **Con la implementación aprobada (1169):** 2304 y 1857 pasan, ninguna falla y ninguna omitida.
- **Con CP-2244 reforzada (1173),** que está en la primera parte: la primera parte de nuevo, **2304 pasan**.

**Total con el estado final: 4161 pasan, ninguna falla y ninguna omitida.** Pasa CP-2244, que fallaba en la fase roja. Los hooks de pre-commit pasan; `manage.py check` no encuentra problemas; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2244 (el admin) | pasa |
| CP-2245 (el recorrido de CU-118) | pasa |
| CP-2200 a CP-2243 | pasan, sin cambios |
