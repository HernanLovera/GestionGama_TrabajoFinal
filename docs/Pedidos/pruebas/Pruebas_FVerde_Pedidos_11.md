# Pruebas — Fase verde 11 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: el admin del módulo y la limpieza del inventario (D-1044 a D-1046) |
| **Pruebas** | CP-1955 a CP-1957 (`apps/pedidos/tests/test_admin.py`); CP-1958 (`apps/proveedores/tests/test_comandos.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_11.md](Pruebas_FRoja_Pedidos_11.md) |
| **Implementación** | [IMPL-184](../implementaciones/IMPL-184_admin_de_pedidos.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2198 pasan, 1 omitida) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1598 pasan).

**3796 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 4 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Después de la mutación

Con la respuesta 692 del autor se agregó a CP-1956 paso 3 que el costado de la lista ofrezca los dos filtros. En el proyecto, `pytest apps/pedidos/tests/test_admin.py`: 3 pasan; los hooks pasan.
