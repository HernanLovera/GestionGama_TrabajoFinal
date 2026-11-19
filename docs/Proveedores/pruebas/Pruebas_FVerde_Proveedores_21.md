# Pruebas — Fase verde 21 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores: paso 13, el admin del módulo y la limpieza del inventario (D-988 a D-991) |
| **Pruebas** | CP-1825 a CP-1832 |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_27.md](Pruebas_FRoja_Proveedores_27.md) |
| **Implementación** | [IMPL-171](../implementaciones/IMPL-171_admin_de_proveedores.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (19/11/2026). Sin migración. Con ella, CP-1832 ejecuta lo que queda pendiente al terminar la limpieza (los archivos se borran del disco recién cuando la limpieza termina bien), aprobado por el autor. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2192 pasan, 5 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1339 pasan, 2 omitidas).

**3531 pasan, 0 fallan y 7 omitidas.** Pasan las 8 que fallaban en la fase roja; las omitidas son las de siempre. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Clase | Prueba | Resultado |
|---|---|---|---|
| `test_admin.py` | `TestAdminProveedores` | `test_lo_que_no_se_hace_desde_el_admin_de_proveedores` (CP-1825) | PASÓ |
| `test_admin.py` | `TestAdminProveedores` | `test_modificar_un_proveedor_desde_el_admin` (CP-1826) | PASÓ |
| `test_admin.py` | `TestAdminProveedores` | `test_dar_de_baja_desde_el_admin` (CP-1827) | PASÓ |
| `test_admin.py` | `TestAdminProveedores` | `test_busqueda_y_filtro_en_el_admin_de_proveedores` (CP-1828) | PASÓ |
| `test_admin.py` | `TestAdminProveedoresSimultaneo` | `test_la_modificacion_no_reactiva_a_un_proveedor_dado_de_baja` (CP-1829) | PASÓ |
| `test_admin.py` | `TestAdminProveedores` | `test_el_catalogo_y_los_archivos_en_el_admin` (CP-1830) | PASÓ |
| `test_admin.py` | `TestAdminProveedores` | `test_las_consultas_y_las_respuestas_en_el_admin` (CP-1831) | PASÓ |
| `test_comandos.py` | `TestLimpiarElInventario` | `test_limpiar_el_inventario_borra_tambien_lo_de_proveedores` (CP-1832) | PASÓ |
