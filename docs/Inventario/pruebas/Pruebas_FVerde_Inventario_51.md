# Pruebas — Fase verde 51 (TDD) — Modificar el precio de compra en masa

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Inventario: el caso de uso &quot;Modificar precio en masa&quot; (D-1283 a D-1293). Roles: el permiso nuevo (D-1284). Auditoría y notificaciones: la operación nueva en sus listas. |
| **Pruebas** | CP-2248 a CP-2261 (`apps/inventario/tests/test_vistas_precio_en_masa.py`); CP-1032, CP-1033, CP-1061 y CP-1067 y el rol de ejemplo Repositor (roles); la cobertura de los logs (auditoría) y la tabla de destinatarios (notificaciones) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_49.md](Pruebas_FRoja_Inventario_49.md) |
| **Cambios en el proyecto** | El código aprobado por el autor (respuesta 1211, 24/11/2026). En las subcategorías no se ofrece &quot;Todas&quot; (respuesta 1210). La migración `roles/0010_permiso_de_precio_en_masa.py`, aplicada en la base de desarrollo después de respaldarla (respuesta 1212). Dos correcciones de pruebas aprobadas (1211): CP-2258 inicia la sesión dentro de la hora congelada, y una línea de `test_comandos.py` queda con el formato que pide black. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba, a pedido del autor solo las pruebas de los módulos que cambian (D-1293): `pytest apps/inventario apps/auditoria apps/notificaciones apps/roles --create-db`. `manage.py check` y `makemigrations --check` no encuentran problemas. Los hooks (black, ruff y bandit) pasan.

## 2. Resumen

- **1252 pasan y ninguna falla.**
- Pasan las 34 ejecuciones que fallaban en la fase roja: las 29 de las pruebas nuevas, las 3 de roles que cuentan los permisos y las 2 de cobertura.

## 3. Correcciones de pruebas

| Prueba | Qué pasaba | Corrección |
|---|---|---|
| CP-2258 | Iniciaba la sesión a la hora real y aplicaba el cambio a las 10:00 congeladas. Como la sesión vence a las 2 horas, fuera de esa franja horaria la sesión aparecía vencida y no se modificaba nada (falló a las 3:40). | La sesión se inicia dentro de la hora congelada. |
| Rol Repositor (`test_comandos.py`) | La línea de los permisos excluidos superaba el largo de black, y el hook bloqueaba el commit. | La línea partida, con el formato de black. |
