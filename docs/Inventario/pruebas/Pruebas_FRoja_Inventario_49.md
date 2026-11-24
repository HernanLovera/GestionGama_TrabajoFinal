# Pruebas — Fase roja 49 (TDD) — Modificar el precio de compra en masa

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Inventario: el caso de uso nuevo &quot;Modificar precio en masa&quot; (D-1283 a D-1293). Roles: el permiso nuevo (D-1284). Auditoría y notificaciones: la operación nueva en sus listas. |
| **Pruebas** | CP-2248 a CP-2261 (`apps/inventario/tests/test_vistas_precio_en_masa.py`); con el permiso nuevo, CP-1032 y CP-1067 (`apps/roles/tests/test_models.py`), CP-1061 (`test_admin.py`) y el rol de ejemplo Repositor (`test_comandos.py`); la operación nueva en la cobertura de los logs (`apps/auditoria/tests/test_cobertura.py`) y en la tabla de destinatarios (`apps/notificaciones/tests/test_destinatarios.py`) |
| **Cambios en el proyecto** | Los documentos aprobados por el autor (respuesta 1206, 24/11/2026): [PRUEBAS_inventario_precio_en_masa.md](PRUEBAS_inventario_precio_en_masa.md); el permiso 41 en `docs/Roles/pruebas/PRUEBAS_roles_modelos.md` (respuesta 1208). Las pruebas, aprobadas con sus nombres (respuestas 1207 y 1208). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba, a pedido del autor solo las pruebas de los módulos que cambian (D-1293): `pytest apps/inventario apps/auditoria apps/notificaciones apps/roles --create-db`.

## 2. Resumen

- **34 fallan y 1218 pasan.**
- Fallan las 29 ejecuciones de las pruebas nuevas: no existen las direcciones del caso de uso.
- Fallan las 3 de roles que cuentan los permisos: todavía son 40.
- Fallan las 2 de cobertura: la operación &quot;Modificación de precio en masa&quot; todavía no está en la lista de auditoría ni en la de destinatarios.

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-2248 a CP-2261 (29 ejecuciones) | fallan | `NoReverseMatch`: no existen `inventario:mostrar_precio_en_masa`, `confirmar_precio_en_masa` ni `aplicar_precio_en_masa`. |
| CP-1032 | falla | Falta el permiso `inventario.modificar_precio_en_masa`. |
| CP-1067, CP-1061 | fallan | Hay 40 permisos y se esperan 41. |
| Cobertura de los logs | falla | &quot;Modificación de precio en masa&quot; tiene su caso (CP-2259), pero no está en la lista de las operaciones de auditoría. |
| Tabla de destinatarios | falla | &quot;Modificación de precio en masa&quot; está en la tabla, pero ninguna operación la anuncia todavía. |
| CP-1033 y el rol Repositor | pasan | El permiso todavía no existe: ni el Empleado ni el Repositor lo tienen, como se espera. |
