# Pruebas — Fase verde 5 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2d, los logs de usuarios y de roles (D-1159 a D-1166) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2098 a CP-2110 (`apps/usuarios/tests/test_auditoria.py`) y CP-2111 a CP-2113 (`apps/roles/tests/test_auditoria.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_usuarios_roles.md](PRUEBAS_auditoria_usuarios_roles.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_5.md](Pruebas_FRoja_Auditoria_5.md) |
| **Implementación** | [IMPL-200](../implementaciones/IMPL-200_logs_de_usuarios_y_roles.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuestas 964 y 965): `apps/usuarios/auditoria.py` y `apps/roles/auditoria.py` (nuevos); los logs del registro en `apps/usuarios/models.py` y en las vistas del registro y de Google; las instancias en las vistas de usuarios, de Mi cuenta y de roles. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2169 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1833 pasan).

**4002 pasan, 0 fallan y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

CP-2114 se agregó después, por la mutación (respuestas 966 y 967); con él, en el proyecto pasan las 31 pruebas de auditoría de usuarios y de roles y de `test_google.py`.

## 2. Lo que pasó antes, en la copia

- **El usuario de la sesión.** Con la primera versión fallaban CP-2107 y CP-2110: `request.user` llega envuelto en un objeto de Django y su tipo no es el modelo. Se corrigió leyendo el modelo con `usuario._meta.model`.
- **CP-1656.** Esa prueba de usuarios, anterior a la auditoría, falló con la primera versión de la solicitud con Google: el rechazo deshacía lo que otra operación había dejado guardado. Se corrigió con el manejo del rechazo de `ejecutar_operacion` (paso 2a). Con eso, en la copia pasaron las 458 pruebas de usuarios, roles y auditoría.
- Las dos correcciones se informaron al autor antes de aprobar (respuesta 964).

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2098 a CP-2110 (13 pruebas) | pasan |
| CP-2111 a CP-2113 (3 pruebas) | pasan |
| CP-1656 y el resto de `test_google.py` | pasan |
