# Pruebas — Fase roja 11 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: el admin del módulo y la limpieza del inventario (D-1044 a D-1046) |
| **Pruebas** | CP-1955 a CP-1957 (`apps/pedidos/tests/test_admin.py`, sección 10); CP-1958 (`apps/proveedores/tests/test_comandos.py`, junto a CP-1832) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_9.md](Pruebas_FRoja_Pedidos_9.md) (el paso 11, las pruebas que simulaban, no tuvo fase roja) |
| **Cambios en el proyecto** | Solo las pruebas y el documento de pruebas, aprobados por el autor (respuestas 687 a 691, 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos/tests/test_admin.py apps/proveedores/tests/test_comandos.py`.

## 2. Resumen

**4 fallan y 2 pasan** (las dos de la limpieza que ya existían, CP-1832 y CP-1833). Las que fallan, por lo que falta implementar.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| CP-1955 a CP-1957 | 3 | Los pedidos no están en el admin: no existen sus direcciones (`admin:pedidos_pedido_changelist`, `admin:pedidos_pedido_change`). |
| CP-1958 | 1 | La limpieza se corta: los pedidos protegen a las consultas (`ProtectedError`). |
