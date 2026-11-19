# Pruebas — Fase roja 27 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores: paso 13, el admin del módulo y la limpieza del inventario (D-988 a D-991) |
| **Pruebas** | CP-1825 a CP-1831 (`test_admin.py`, sección 22) y CP-1832 (`test_comandos.py`, sección 23) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_26.md](Pruebas_FRoja_Proveedores_26.md) |
| **Cambios en el proyecto** | Solo las pruebas y el documento de pruebas, aprobados por el autor (respuestas 508 a 515, 19/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_admin.py apps/proveedores/tests/test_comandos.py`.

## 2. Resumen

**Las 8 fallan**, todas por lo que falta implementar: los modelos del módulo todavía no están en el admin, y `poblar_inventario --limpiar` no borra lo de proveedores, así que falla por los productos consultados, que están protegidos.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `test_admin.py::TestAdminProveedores::test_lo_que_no_se_hace_desde_el_admin_de_proveedores` | falla | Los proveedores no están en el admin (no existe su página). |
| `test_admin.py::TestAdminProveedores::test_modificar_un_proveedor_desde_el_admin` | falla | Los proveedores no están en el admin. |
| `test_admin.py::TestAdminProveedores::test_dar_de_baja_desde_el_admin` | falla | Los proveedores no están en el admin (no existe su página). |
| `test_admin.py::TestAdminProveedores::test_busqueda_y_filtro_en_el_admin_de_proveedores` | falla | Los proveedores no están en el admin (no existe su página). |
| `test_admin.py::TestAdminProveedores::test_el_catalogo_y_los_archivos_en_el_admin` | falla | Los catálogos no están en el admin (no existe su página). |
| `test_admin.py::TestAdminProveedores::test_las_consultas_y_las_respuestas_en_el_admin` | falla | Las consultas no están en el admin (no existe su página). |
| `test_admin.py::TestAdminProveedoresSimultaneo::test_la_modificacion_no_reactiva_a_un_proveedor_dado_de_baja` | falla | Los proveedores no están en el admin. |
| `test_comandos.py::TestLimpiarElInventario::test_limpiar_el_inventario_borra_tambien_lo_de_proveedores` | falla | La limpieza no borra lo de proveedores: los productos consultados están protegidos y el comando falla. |
