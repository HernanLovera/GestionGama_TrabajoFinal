# Pruebas — Fase verde 6 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: pasos 7 y 8, la pantalla de informes (D-1106 a D-1114) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2018 a CP-2025 (`apps/informes/tests/test_vistas_informes.py`) |
| **Documentos de pruebas** | [PRUEBAS_informes_pantalla.md](PRUEBAS_informes_pantalla.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_6.md](Pruebas_FRoja_Informes_6.md) |
| **Implementación** | [IMPL-192](../implementaciones/IMPL-192_pantalla_de_informes.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor con sus funciones internas y la propiedad `nombre_del_periodo` (respuesta 824): `apps/informes/forms.py`, `apps/informes/urls.py`, `apps/informes/views/` y las plantillas de la pantalla, la tabla y la ventana del informe (nuevos), `static/css/informes.css` (nuevo), la propiedad en `apps/informes/models.py` y la entrada &quot;Informes&quot; de `templates/partials/sidebar.html`. La línea del módulo en `config/urls.py` la agregó el autor (verificada igual a la de la copia). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2092 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1793 pasan).

**3885 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 8 pruebas que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2018 a CP-2025 (8 pruebas) | pasan |
