# Pruebas — Fase roja 7 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: los pedidos en los pendientes del proveedor (CU-37; D-1027 a D-1029) |
| **Pruebas** | CP-1851 (`apps/pedidos/tests/test_models.py`); CP-1405 y CP-1407 (`apps/proveedores/tests/test_models.py`); CP-1478 (`apps/proveedores/tests/test_vistas_abm.py`); CP-1814 a CP-1818, CP-1922 y CP-1823 (`apps/proveedores/tests/test_vistas_proveedores.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_6.md](Pruebas_FRoja_Pedidos_6.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 636 a 641, 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_vistas_proveedores.py apps/proveedores/tests/test_vistas_abm.py apps/proveedores/tests/test_models.py apps/pedidos/tests/test_models.py`.

## 2. Resumen

**4 fallan y 219 pasan.** Las que fallan, por lo que falta implementar: el punto de contacto todavía devuelve los códigos y la ventana todavía muestra la lista de códigos. Los casos de la baja (CP-1405, CP-1407 y CP-1478) y los que solo dejaron de simular (CP-1814, CP-1816 a CP-1818) pasan: cambió cómo se arman sus datos, no lo que verifican.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| CP-1851 | 1 | `pedidos_pendientes_del_proveedor` devuelve los códigos, no los pedidos. |
| CP-1815 | 1 | En &quot;Pedidos pendientes&quot; no hay una tabla (sin encabezado). |
| CP-1922 | 1 | No hay filas de pedidos con el botón &quot;Ver&quot;. |
| CP-1823 | 1 | Paso 3: no hay filas de pedidos con el botón &quot;Ver&quot;. |
