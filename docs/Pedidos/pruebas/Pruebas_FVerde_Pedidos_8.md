# Pruebas — Fase verde 8 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: realizar un pedido desde una consulta (CU-34 secuencia alternativa 3; D-1030 a D-1035) |
| **Pruebas** | CP-1923 a CP-1929 (`apps/pedidos/tests/test_models.py`, sección 8); CP-1930 a CP-1941 (`apps/pedidos/tests/test_vistas_pedido_desde_consulta.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_8.md](Pruebas_FRoja_Pedidos_8.md) |
| **Implementación** | [IMPL-180](../implementaciones/IMPL-180_pedido_desde_una_consulta.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2198 pasan, 3 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1581 pasan).

**3779 pasan, 0 fallan y 3 omitidas.** Pasan las 40 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Pruebas | Casos | Resultado |
|---|---|---|---|
| `apps/pedidos/tests/test_models.py` (sección 8) | 10 | CP-1923 a CP-1929 | PASARON |
| `apps/pedidos/tests/test_vistas_pedido_desde_consulta.py` | 30 | CP-1930 a CP-1941 | PASARON |

## 3. Después de la mutación

Con las respuestas 666 y 667 del autor se agregaron CP-1934 paso 3 (aceptar sin agregar nada) y, en CP-1932 paso 1, que la sugerencia agregue con la dirección de la ventana y con su formulario. En el proyecto, `pytest apps/pedidos/tests/test_vistas_pedido_desde_consulta.py`: 30 pasan; los hooks pasan.
