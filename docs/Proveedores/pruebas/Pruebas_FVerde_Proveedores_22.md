# Pruebas — Fase verde 22 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de proveedores: paso 10a, la consulta automática (CU-35) y el tope de la cantidad de reposición (D-1036 a D-1039) |
| **Pruebas** | CP-1942 a CP-1947 (`apps/proveedores/tests/test_models.py`, sección 25); en inventario, CP-85, CP-110, CP-232, CP-1304, CP-1305 y CP-1308 |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_28.md](Pruebas_FRoja_Proveedores_28.md) |
| **Implementación** | [IMPL-181](../implementaciones/IMPL-181_consulta_automatica.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026), con la migración `inventario/0011_tope_de_la_cantidad_de_reposicion`, aplicada con su permiso después del respaldo `gamagestion_antes_tope_reposicion_20261120.dump`. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2201 pasan, 1 omitida) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1592 pasan).

**3793 pasan, 0 fallan y 1 omitida.** Pasan las 17 que fallaban en la fase roja; CP-110 y CP-232 dejaron de estar omitidas (de 3 omitidas queda 1, CP-281, la baja de un producto con todos los módulos). Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas de este paso

| Archivo | Casos | Resultado |
|---|---|---|
| `apps/proveedores/tests/test_models.py` (sección 25) | CP-1942 a CP-1947 | PASARON |
| `apps/inventario/tests/test_models.py` | CP-85, CP-110, CP-1308 | PASARON |
| `apps/inventario/tests/test_vistas_umbral.py` | CP-232 | PASÓ |
| `apps/inventario/tests/test_vistas_alta_producto.py` | CP-1304 | PASÓ |
| `apps/inventario/tests/test_vistas_modificar_producto.py` | CP-1305 | PASÓ |
