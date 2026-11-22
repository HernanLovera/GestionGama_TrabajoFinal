# Pruebas — Fase verde 8 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Informes estadísticos: pasos 9 y 10, el admin (D-1123 a D-1126) y los recorridos completos (D-1127); correcciones de la ventana del período (D-1115) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2035 a CP-2041 y CP-2026 |
| **Documentos de pruebas** | [PRUEBAS_informes_modelos.md](PRUEBAS_informes_modelos.md), [PRUEBAS_informes_automatico.md](PRUEBAS_informes_automatico.md), [PRUEBAS_informes_a_pedido.md](PRUEBAS_informes_a_pedido.md), [PRUEBAS_informes_pantalla.md](PRUEBAS_informes_pantalla.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_8.md](Pruebas_FRoja_Informes_8.md) |
| **Implementación** | [IMPL-194](../implementaciones/IMPL-194_admin_y_recorridos_de_informes.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 866): `apps/informes/admin.py` (nuevo: `InformeVentaAdmin`, con `nombre_del_archivo`, e `InformeVenVentaInline` e `InformeVenReservaInline`); en la ventana del período, la clase `modal-campo` en las filas y sin `data-sin-carga` (también en la confirmación); `static/css/informes.css`. La prueba CP-2037 corregida en lo esperado: el admin muestra las fechas como &quot;1 Oct. 2026&quot; (respuesta 866). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2092 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1821 pasan).

**3913 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 4 pruebas que fallaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2035 a CP-2037 (el admin) | pasan |
| CP-2026 (la pantalla de carga al tocar &quot;Aceptar&quot;) | pasa |
| CP-2038 a CP-2041 (los recorridos de CU-54 a CU-57) | pasan |
