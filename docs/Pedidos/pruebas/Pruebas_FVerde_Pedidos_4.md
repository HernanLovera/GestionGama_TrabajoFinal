# Pruebas — Fase verde 4 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: paso 4, consultar un pedido (CU-105; D-1016 y D-1017) |
| **Pruebas** | CP-1893 a CP-1901 (`apps/pedidos/tests/test_vistas_ver_pedido.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_4.md](Pruebas_FRoja_Pedidos_4.md) |
| **Implementación** | [IMPL-176](../implementaciones/IMPL-176_consultar_pedido.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2197 pasan, 4 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1510 pasan).

**3707 pasan, 0 fallan y 4 omitidas.** Pasan las 12 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Pruebas | Casos | Resultado |
|---|---|---|---|
| `apps/pedidos/tests/test_vistas_ver_pedido.py` | 12 | CP-1893 a CP-1901 | PASARON |
