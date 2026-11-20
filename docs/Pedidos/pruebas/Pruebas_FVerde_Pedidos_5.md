# Pruebas — Fase verde 5 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: confirmar la llegada (CU-103; D-1018 a D-1021) |
| **Pruebas** | CP-1902 a CP-1910 (`apps/pedidos/tests/test_vistas_llegada.py`); CP-112 (`apps/inventario/tests/test_models.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_5.md](Pruebas_FRoja_Pedidos_5.md) |
| **Implementación** | [IMPL-177](../implementaciones/IMPL-177_confirmar_llegada.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2198 pasan, 3 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1522 pasan).

**3720 pasan, 0 fallan y 3 omitidas.** Pasan las 13 que fallaban en la fase roja. Las omitidas bajan de 4 a 3: CP-112 dejó de estar omitido (D-1020). Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Pruebas | Casos | Resultado |
|---|---|---|---|
| `apps/pedidos/tests/test_vistas_llegada.py` | 12 | CP-1902 a CP-1910 | PASARON |
| `apps/inventario/tests/test_models.py` | 1, sin la omisión | CP-112 | PASÓ |
