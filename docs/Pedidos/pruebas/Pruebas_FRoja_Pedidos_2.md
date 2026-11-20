# Pruebas — Fase roja 2 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de pedidos: paso 2, la pantalla de pedidos (D-1001 a D-1005) |
| **Pruebas** | CP-1855 a CP-1867 (`apps/pedidos/tests/test_vistas_pedidos.py`); CP-1868 (`apps/roles/tests/test_models.py`); los adaptados CP-1032, CP-1033, CP-1055, CP-1061, CP-1067, CP-1124 y CP-1193 (roles) y CP-1126, CP-1146, CP-1148 y CP-1149 (usuarios) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_1.md](Pruebas_FRoja_Pedidos_1.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 547 a 559, 19/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos/tests/test_vistas_pedidos.py apps/roles/tests/test_models.py apps/roles/tests/test_admin.py apps/roles/tests/test_alta_rol.py apps/usuarios/tests/test_servicios.py apps/usuarios/tests/test_sesion.py`.

## 2. Resumen

**42 fallan y 111 pasan.** Las que pasan son las demás de esos archivos; las que fallan, todas por lo que falta implementar: la pantalla de pedidos (no existe su dirección), los tres permisos nuevos (los casos siguen contando 37 permisos y 32 del Empleado) y la pantalla de inicio y el menú (pedidos y proveedores no están en la lista; el botón "Pedidos" se muestra sin el permiso).

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| `test_vistas_pedidos.py` (CP-1855 a CP-1867) | 29 | No existe la dirección `pedidos:pedidos`. |
| `roles/test_models.py`: CP-1032, CP-1033, CP-1067, CP-1055 paso 2 y CP-1124 | 5 | No existen los tres permisos de pedidos: hay 37 permisos y el Empleado tiene 32. |
| `roles/test_models.py`: CP-1868 | 1 | No existe la migración `0009_permisos_de_pedidos`: los permisos no se crean. |
| `roles/test_admin.py`: CP-1061 | 1 | Hay 37 permisos, no 40. |
| `roles/test_alta_rol.py`: CP-1193 | 1 | La ventana del alta no tiene el módulo Pedidos. |
| `usuarios/test_servicios.py`: CP-1126 | 1 | Hay 37 permisos, no 40. |
| `usuarios/test_sesion.py`: CP-1146 (pedidos y proveedores) | 2 | La pantalla de inicio no considera pedidos ni proveedores. |
| `usuarios/test_sesion.py`: CP-1148 y CP-1149 | 2 | El menú muestra el botón "Pedidos" sin el permiso. |
