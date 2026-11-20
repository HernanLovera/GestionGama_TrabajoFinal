# Pruebas — Fase verde 9 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: paso 10b, el pedido automático (CU-102; D-1040 a D-1042) |
| **Pruebas** | CP-1948 a CP-1950 (`apps/pedidos/tests/test_models.py`, sección 9); CP-1951 a CP-1953 (`apps/proveedores/tests/test_models.py`, sección 26); CP-1954 (`apps/pedidos/tests/test_vistas_pedido_automatico.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_9.md](Pruebas_FRoja_Pedidos_9.md) |
| **Implementación** | [IMPL-182](../implementaciones/IMPL-182_pedido_automatico.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2201 pasan, 1 omitida) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1599 pasan).

**3800 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 6 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas de este paso

| Archivo | Casos | Resultado |
|---|---|---|
| `apps/pedidos/tests/test_models.py` (sección 9) | CP-1948 a CP-1950 | PASARON |
| `apps/proveedores/tests/test_models.py` (sección 26) | CP-1951 a CP-1953 | PASARON |
| `apps/pedidos/tests/test_vistas_pedido_automatico.py` | CP-1954 | PASÓ |
