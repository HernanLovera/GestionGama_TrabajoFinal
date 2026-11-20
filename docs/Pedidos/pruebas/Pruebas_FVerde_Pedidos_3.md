# Pruebas — Fase verde 3 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: paso 3, crear un pedido a mano (CU-101; D-1008 a D-1015) |
| **Pruebas** | CP-1871 a CP-1874 (`apps/pedidos/tests/test_models.py`, sección 7); CP-1875 a CP-1891 (`apps/pedidos/tests/test_vistas_crear_pedido.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_3.md](Pruebas_FRoja_Pedidos_3.md) |
| **Implementación** | [IMPL-175](../implementaciones/IMPL-175_crear_pedido.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), sin migración. Con ella, dos correcciones de las pruebas, mostradas al autor en el diff y aprobadas: CP-1881 paso 3 (la búsqueda "pin" también encuentra "Martillo car**pin**tero": el sistema hace lo correcto y se corrigió lo esperado, en la prueba y en el documento) y CP-1887, CP-1889 y CP-1891 (la sesión se inicia a la hora fijada de la prueba; con la hora real vencía por inactividad). |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2197 pasan, 4 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1492 pasan).

**3689 pasan, 0 fallan y 4 omitidas.** Pasan las 75 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Pruebas | Casos | Resultado |
|---|---|---|---|
| `apps/pedidos/tests/test_models.py` | `TestRealizar` (11, con sus variantes) | CP-1871 a CP-1874 | PASARON |
| `apps/pedidos/tests/test_vistas_crear_pedido.py` | 64 (con sus variantes) | CP-1875 a CP-1891 | PASARON |
