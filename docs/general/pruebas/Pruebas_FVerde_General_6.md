# Pruebas — Fase verde general 6 (TDD)

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | El filtro de estado con botones de opción en la pestaña de las consultas (D-1006) y en la pantalla de usuarios (D-1007) |
| **Pruebas** | CP-1869, CP-1870 y CP-1581 paso 2 (adaptado) |
| **Ejecución anterior** | [Pruebas_FRoja_General_6.md](Pruebas_FRoja_General_6.md) |
| **Implementación** | [IMPL-174](../implementaciones/IMPL-174_filtro_de_estado_con_botones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (19/11/2026). Sin migración. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2197 pasan, 4 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1417 pasan).

**3614 pasan, 0 fallan y 4 omitidas.** Pasan las 2 que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

| Archivo | Prueba | Caso | Resultado |
|---|---|---|---|
| `apps/proveedores/tests/test_vistas_consultas.py` | `TestElFiltroDeEstadoConBotones::test_los_botones_del_filtro_de_estado` | CP-1869 | PASÓ |
| `apps/usuarios/tests/test_usuarios.py` | `TestElFiltroDeEstadoConBotones::test_los_botones_del_filtro_de_estado` | CP-1870 | PASÓ |
