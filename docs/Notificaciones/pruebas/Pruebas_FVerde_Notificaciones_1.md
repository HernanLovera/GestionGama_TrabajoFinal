# Pruebas — Fase verde 1 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 1, el modelo (D-1238 a D-1243) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2200 a CP-2204 (`apps/notificaciones/tests/test_models.py`) |
| **Documentos de pruebas** | [PRUEBAS_notificaciones_modelos.md](PRUEBAS_notificaciones_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Notificaciones_1.md](Pruebas_FRoja_Notificaciones_1.md) |
| **Implementación** | [IMPL-210](../implementaciones/IMPL-210_modelo_de_notificaciones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor con sus nombres nuevos (respuesta 1093), con la operación de hasta 200 caracteres (pedido del autor del 23/11/2026, anotado en D-1239 y en la sección 1.14): `apps/notificaciones/models.py` y la migración `notificaciones/0001_initial`. La migración se aplicó a la base de desarrollo con el permiso del autor (respuesta 1094), después de respaldarla (`respaldos/gamagestion_antes_notificaciones_20261123.dump`): quedaron las dos tablas vacías. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/notificaciones apps/roles apps/usuarios` (2252 pasan) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4109 pasan, ninguna falla y ninguna omitida.** Pasan las 8 pruebas que no cargaban en la fase roja. Los hooks de pre-commit pasan (la primera vez, black dio formato a la migración generada); `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2200 | pasa |
| CP-2201 (3 pruebas) | pasan |
| CP-2202 | pasa |
| CP-2203 (2 pruebas) | pasan |
| CP-2204 | pasa |
