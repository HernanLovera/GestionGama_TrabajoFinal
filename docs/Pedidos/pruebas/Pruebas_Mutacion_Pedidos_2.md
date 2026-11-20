# Pruebas — Mutación 2 — Pedidos

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | Paso 2, la pantalla de pedidos (D-1001 a D-1005): la vista, el formulario de los filtros, la pantalla y su tabla, el botón del menú, la pantalla de inicio y la migración de los permisos |
| **Pruebas** | Para cada mutante: `apps/pedidos/tests/test_vistas_pedidos.py`, `apps/usuarios/tests/test_sesion.py` y, de `apps/roles/tests/test_models.py`, `TestPermisosYRolesIniciales` y `TestMigracionDeLosPermisosDePedidos` |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_1.md](Pruebas_Mutacion_Pedidos_1.md) |
| **Implementación** | [IMPL-173](../implementaciones/IMPL-173_pantalla_de_pedidos.md) |
| **Método** | 28 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**28 de 28 detectados.** Ninguno sobrevive.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| V01 | sin controlar el permiso | `views/pedidos.py` | Detectado (CP-1855) |
| V02 | sin la búsqueda por código | `views/pedidos.py` | Detectado (CP-1860, CP-1861, CP-1862, CP-1865) |
| V03 | la búsqueda distingue mayúsculas | `views/pedidos.py` | Detectado (CP-1862, CP-1865) |
| V04 | sin el filtro por estado | `views/pedidos.py` | Detectado (CP-1863, CP-1865) |
| V05 | la fecha solo por la creación | `views/pedidos.py` | Detectado (CP-1864) |
| V06 | la fecha solo por la finalización | `views/pedidos.py` | Detectado (CP-1864, CP-1865) |
| V07 | del más viejo al más nuevo | `views/pedidos.py` | Detectado (CP-1858, CP-1860, CP-1862, CP-1863, CP-1866) |
| V08 | 16 por página | `views/pedidos.py` | Detectado (CP-1860, CP-1865) |
| V09 | las páginas sin los filtros | `views/pedidos.py` | Detectado (CP-1865) |
| V10 | al buscar, la pantalla entera | `views/pedidos.py` | Detectado (CP-1865) |
| F01 | la búsqueda con los espacios | `forms.py` | Detectado (CP-1862, CP-1865) |
| F02 | cualquier estado restringe | `forms.py` | Detectado (CP-1866) |
| P01 | Crear pedido sin el permiso | `pedidos.html` | Detectado (CP-1859) |
| P02 | sin Limpiar filtros | `pedidos.html` | Detectado (CP-1857) |
| T01 | los botones de confirmar sin el permiso | `_tabla_pedidos.html` | Detectado (CP-1859) |
| T02 | los botones de confirmar en todos los pedidos | `_tabla_pedidos.html` | Detectado (CP-1858) |
| T03 | sin la raya de la finalización | `_tabla_pedidos.html` | Detectado (CP-1858) |
| T04 | la fecha de creación con la hora | `_tabla_pedidos.html` | Detectado (CP-1858) |
| T05 | sin el proveedor | `_tabla_pedidos.html` | Detectado (CP-1858) |
| T06 | sin resultados dice que no hay pedidos | `_tabla_pedidos.html` | Detectado (CP-1861) |
| T07 | sin el contador del encabezado | `_tabla_pedidos.html` | Detectado (CP-1865) |
| M01 | el botón del menú sin el permiso | `sidebar.html` | Detectado (CP-1148, CP-1149, CP-1856) |
| M02 | el botón del menú no lleva a la pantalla | `sidebar.html` | Detectado (CP-1856) |
| M03 | el botón del menú no queda marcado | `sidebar.html` | Detectado (CP-1856) |
| U01 | la pantalla de inicio sin pedidos | `usuarios/servicios.py` | Detectado (CP-1146) |
| U02 | la pantalla de inicio sin proveedores | `usuarios/servicios.py` | Detectado (CP-1146) |
| R01 | los permisos solo para el Gerente | `roles/0009_permisos_de_pedidos.py` | Detectado (CP-1033, CP-1856, CP-1857, CP-1858, CP-1859, CP-1860, CP-1861, CP-1862, CP-1863, CP-1864, CP-1865, CP-1866, CP-1868) |
| R02 | deshacerla no borra los permisos | `roles/0009_permisos_de_pedidos.py` | Detectado (CP-1868) |
