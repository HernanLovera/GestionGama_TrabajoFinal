# Pruebas — Fase roja 26 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores: paso 11, los pendientes del proveedor y la ventana de la consulta (CU-37 y CU-41, D-985 a D-987) |
| **Pruebas** | CP-1814 a CP-1818 y CP-1823 (`test_vistas_proveedores.py`, secciones 51 y 53); CP-1819 a CP-1822 y CP-1824 (`test_vistas_consultas.py`, secciones 52 y 53); los adaptados CP-1445, CP-1446, CP-1581 paso 2 y CP-1582 pasos 2 a 4 |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_25.md](Pruebas_FRoja_Proveedores_25.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 497 a 507, 19/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_vistas_proveedores.py apps/proveedores/tests/test_vistas_consultas.py`.

## 2. Resumen

**15 fallan y 64 pasan.** Las que pasan son las demás de las dos pantallas; las que fallan, todas por lo que falta implementar: los rótulos nuevos de las dos columnas y sus botones, la ventana de los pendientes (con su pedido al punto de contacto de pedidos) y la ventana de la consulta.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `test_vistas_proveedores.py::TestLaPantalla::test_barra_y_columnas` | falla | La columna todavía se llama "Pedido pendiente". |
| `test_vistas_proveedores.py::TestLaPantalla::test_botones_de_cada_proveedor` | falla | El botón todavía dice "Ver pedidos pendientes" y no abre nada. |
| `test_vistas_proveedores.py::TestLosPendientesDelProveedor::test_los_pendientes_del_proveedor` | falla | No existe la ventana de los pendientes (ni su pedido al punto de contacto de pedidos). |
| `test_vistas_proveedores.py::TestLosPendientesDelProveedor::test_con_pedidos_pendientes` | falla | No existe la ventana de los pendientes (ni su pedido al punto de contacto de pedidos). |
| `test_vistas_proveedores.py::TestLosPendientesDelProveedor::test_sin_nada_pendiente` | falla | No existe la ventana de los pendientes (ni su pedido al punto de contacto de pedidos). |
| `test_vistas_proveedores.py::TestLosPendientesDelProveedor::test_la_ventana_cierra_las_vencidas` | falla | No existe la ventana de los pendientes (ni su pedido al punto de contacto de pedidos). |
| `test_vistas_proveedores.py::TestLosPendientesDelProveedor::test_lo_que_no_se_puede_ver` | falla | No existe la ventana de los pendientes (ni su pedido al punto de contacto de pedidos). |
| `test_vistas_proveedores.py::TestElRecorridoDeLosPendientes::test_recorrido_completo_de_los_pendientes_de_un_proveedor` | falla | No existe la ventana de los pendientes (ni su pedido al punto de contacto de pedidos). |
| `test_vistas_consultas.py::TestLaPantalla::test_la_barra_y_las_columnas` | falla | La columna todavía se llama "Proveedores". |
| `test_vistas_consultas.py::TestLaLista::test_los_datos_de_cada_fila` | falla | El botón todavía dice "Ver proveedores" y no abre nada. |
| `test_vistas_consultas.py::TestLaVentanaDeLaConsulta::test_la_consulta_manual` | falla | No existe la dirección `proveedores:ver_consulta`. |
| `test_vistas_consultas.py::TestLaVentanaDeLaConsulta::test_la_consulta_automatica` | falla | No existe la dirección `proveedores:ver_consulta`. |
| `test_vistas_consultas.py::TestLaVentanaDeLaConsulta::test_la_ventana_cierra_las_vencidas` | falla | No existe la dirección `proveedores:ver_consulta`. |
| `test_vistas_consultas.py::TestLaVentanaDeLaConsulta::test_lo_que_no_se_puede_ver` | falla | No existe la dirección `proveedores:ver_consulta`. |
| `test_vistas_consultas.py::TestElRecorridoDeLaConsulta::test_recorrido_completo_de_la_consulta_de_una_consulta_de_disponibilidad` | falla | La pestaña todavía no tiene el botón "Ver consulta". |
