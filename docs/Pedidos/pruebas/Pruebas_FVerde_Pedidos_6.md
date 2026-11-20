# Pruebas — Fase verde 6 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: confirmar el rechazo (CU-104; D-1022 a D-1026) |
| **Pruebas** | CP-1911 a CP-1921 (`apps/pedidos/tests/test_vistas_rechazo.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_6.md](Pruebas_FRoja_Pedidos_6.md) |
| **Implementación** | [IMPL-178](../implementaciones/IMPL-178_confirmar_rechazo.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2198 pasan, 3 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1539 pasan).

**3737 pasan, 0 fallan y 3 omitidas.** Pasan las 17 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Pruebas | Casos | Resultado |
|---|---|---|---|
| `apps/pedidos/tests/test_vistas_rechazo.py` | 17 | CP-1911 a CP-1921 | PASARON |

## 3. Después de la mutación

Con la respuesta 635 del autor se agregó CP-1913 paso 4 (una aclaración de 200 caracteres con espacios en los extremos), aprobado por el autor. En el proyecto, `pytest apps/pedidos/tests/test_vistas_rechazo.py`: 18 pasan; los hooks pasan.
