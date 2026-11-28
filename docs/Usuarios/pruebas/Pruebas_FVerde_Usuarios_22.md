# Pruebas — Fase verde 22 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 27/11/2026 |
| **Módulo** | Usuarios: Mi cuenta sin la pestaña &quot;Configuración&quot; (D-1300) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1303 (`apps/usuarios/tests/test_mi_cuenta.py::TestLaConsulta::test_la_pestana`) |
| **Documentos de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_16.md](Pruebas_FRoja_Usuarios_16.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (27/11/2026): en `apps/usuarios/templates/usuarios/partials/_modal_mi_cuenta.html` se quitan la pestaña &quot;Configuración&quot; y su panel vacío; la columna de pestañas queda con &quot;Mi cuenta&quot;, y siguen la función `mostrarPestanaMiCuenta(boton)` y las reglas de las pestañas. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios apps/notificaciones` (2347 pasan) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1860 pasan).

**4207 pasan, ninguna falla y ninguna omitida.** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-1303 | pasa (una sola pestaña, &quot;Mi cuenta&quot;, abierta, con su panel y los datos; la función marca la pestaña y muestra su panel) |
| Las demás de Mi cuenta (12) | pasan |
