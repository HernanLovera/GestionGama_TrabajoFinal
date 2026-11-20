# Pruebas — Fase verde 7 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: los pedidos en los pendientes del proveedor (CU-37; D-1027 a D-1029) |
| **Pruebas** | CP-1851; CP-1405, CP-1407 y CP-1478; CP-1814 a CP-1818, CP-1922 y CP-1823 |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_7.md](Pruebas_FRoja_Pedidos_7.md) |
| **Implementación** | [IMPL-179](../implementaciones/IMPL-179_pedidos_en_los_pendientes.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2198 pasan, 3 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1541 pasan).

**3739 pasan, 0 fallan y 3 omitidas.** Pasan las 4 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas de este paso

| Archivo | Casos | Resultado |
|---|---|---|
| `apps/pedidos/tests/test_models.py` | CP-1851 | PASÓ |
| `apps/proveedores/tests/test_models.py` | CP-1405, CP-1407 | PASARON |
| `apps/proveedores/tests/test_vistas_abm.py` | CP-1478 | PASÓ |
| `apps/proveedores/tests/test_vistas_proveedores.py` | CP-1814 a CP-1818, CP-1922, CP-1823 | PASARON |
