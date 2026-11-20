# Pruebas — Fase verde 2 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de pedidos: paso 2, la pantalla de pedidos (D-1001 a D-1005) |
| **Pruebas** | CP-1855 a CP-1868 y los casos adaptados (CP-1032, CP-1033, CP-1055, CP-1061, CP-1067, CP-1124, CP-1193 y CP-1313 de roles; CP-1126, CP-1146, CP-1148 y CP-1149 de usuarios) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_2.md](Pruebas_FRoja_Pedidos_2.md) |
| **Implementación** | [IMPL-173](../implementaciones/IMPL-173_pantalla_de_pedidos.md) |
| **Cambios en el proyecto** | La implementación y la migración `roles/0009_permisos_de_pedidos`, aplicada en desarrollo con respaldo (`respaldos/gamagestion_antes_permisos_de_pedidos_20261119.dump`), aprobadas por el autor (19/11/2026). Con ella se adaptó CP-1313 (la casilla de cada módulo en la ventana de roles: 6 módulos), que no estaba entre los casos previstos en D-1004, mostrado al autor en el diff. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2197 pasan, 4 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1415 pasan).

**3612 pasan, 0 fallan y 4 omitidas.** Pasan las 42 que fallaban en la fase roja. Las omitidas bajan de 6 a 4: CP-1148 y CP-1149 dejaron de estar omitidos (D-1005). Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas y las adaptadas

| Archivo | Pruebas | Casos | Resultado |
|---|---|---|---|
| `apps/pedidos/tests/test_vistas_pedidos.py` | 29 (con sus variantes) | CP-1855 a CP-1867 | PASARON |
| `apps/roles/tests/test_models.py` | `TestMigracionDeLosPermisosDePedidos` y las 5 adaptadas | CP-1868; CP-1032, CP-1033, CP-1055, CP-1067, CP-1124 | PASARON |
| `apps/roles/tests/test_admin.py` | 1 adaptada | CP-1061 | PASÓ |
| `apps/roles/tests/test_alta_rol.py`, `test_modificar_rol.py` | 3 adaptadas | CP-1193, CP-1313 | PASARON |
| `apps/usuarios/tests/test_servicios.py` | 1 adaptada | CP-1126 | PASÓ |
| `apps/usuarios/tests/test_sesion.py` | 4 (2 variantes nuevas y 2 sin omitir) | CP-1146, CP-1148, CP-1149 | PASARON |
