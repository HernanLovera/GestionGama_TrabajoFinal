# Pruebas — Fase roja general 6 (TDD)

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | El filtro de estado con botones de opción en la pestaña de las consultas de disponibilidad (D-1006, en [PRUEBAS_proveedores_pantallas.md](../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md)) y en la pantalla de usuarios (D-1007, en [PRUEBAS_usuarios_pantallas.md](../../Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1869 (`apps/proveedores/tests/test_vistas_consultas.py`), CP-1870 (`apps/usuarios/tests/test_usuarios.py`); adaptado CP-1581 paso 2 |
| **Ejecución anterior** | [Pruebas_FRoja_General_5.md](Pruebas_FRoja_General_5.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 560 a 562, 19/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_vistas_consultas.py apps/usuarios/tests/test_usuarios.py`.

## 2. Resultado

**2 fallan y 71 pasan.** Las dos nuevas fallan por lo que falta implementar: las dos pantallas todavía tienen el desplegable del estado (`<select name="estado">`), sin los botones de opción ni &quot;Limpiar filtros&quot;. Las que pasan son las demás de esos archivos, con CP-1581 ya sin verificar el desplegable.

| Prueba | Por qué falla |
|---|---|
| `test_vistas_consultas.py::TestElFiltroDeEstadoConBotones::test_los_botones_del_filtro_de_estado` (CP-1869) | La pestaña de las consultas todavía tiene el desplegable del estado. |
| `test_usuarios.py::TestElFiltroDeEstadoConBotones::test_los_botones_del_filtro_de_estado` (CP-1870) | La pantalla de usuarios todavía tiene el desplegable del estado. |
