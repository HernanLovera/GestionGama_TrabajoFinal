# Pruebas — Fase verde 7 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Informes estadísticos: paso 6, generar un informe a pedido (D-1115 a D-1122) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2026 a CP-2034 (`apps/informes/tests/test_a_pedido.py`) |
| **Documentos de pruebas** | [PRUEBAS_informes_a_pedido.md](PRUEBAS_informes_a_pedido.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_7.md](Pruebas_FRoja_Informes_7.md) |
| **Implementación** | [IMPL-193](../implementaciones/IMPL-193_informe_a_pedido.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor con sus funciones internas (respuesta 854): `PeriodoInformeForm` en `apps/informes/forms.py`; la tarea `generar_informe_a_pedido`, la constante `MARCA_A_PEDIDO` y los cambios a `_enviar` y `_avisar` en `apps/informes/tasks.py`; las vistas de `apps/informes/views/a_pedido.py` (nuevo) y sus direcciones; las ventanas del período y de la confirmación (nuevas), el botón &quot;Generar informe&quot; y sus estilos. Además, la prueba CP-2003 de `poblar_clientes` y su documento, acomodados a los clientes de ejemplo que el autor cambió en el comando (respuesta 855). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1812 pasan).

En la primera parte, 2091 pasan, 1 omitida y 1 falla: CP-2003 (`apps/clientes/tests/test_comandos.py`), que esperaba los clientes de ejemplo anteriores. El autor había cambiado los clientes en `poblar_clientes.py` (21/11/2026, 21:46). Con la prueba y su documento acomodados a los datos nuevos (respuesta 855), la prueba pasa.

**3904 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 19 pruebas que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2026 a CP-2034 (19 pruebas) | pasan |
| CP-2003 (clientes de ejemplo) | pasa, con los datos nuevos del autor |
