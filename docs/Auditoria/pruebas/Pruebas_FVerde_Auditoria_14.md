# Pruebas — Fase verde 14 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 9, los recorridos completos (D-1237), y CP-281 de inventario |
| **Pruebas** | Todas las del proyecto; detalle de CP-2198, CP-2199 y CP-281 |
| **Documentos de pruebas** | [PRUEBAS_auditoria_generar_reporte.md](PRUEBAS_auditoria_generar_reporte.md), [PRUEBAS_auditoria_pantalla_reportes.md](PRUEBAS_auditoria_pantalla_reportes.md), `docs/Inventario/pruebas/PRUEBAS_inventario_pantallas.md` |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_14.md](Pruebas_FRoja_Auditoria_14.md) |
| **Cambios en el proyecto** | Solo pruebas y documentos (respuesta 1082): los recorridos de CU-60 y CU-62, CP-281 completa y sin omitir, y el estado &quot;Aprobada&quot; de 53 casos que lo tenían vacío. Sin cambios en el código del sistema ni migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2244 pasan) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4101 pasan, ninguna falla y ninguna omitida.** Es la primera fase verde sin pruebas omitidas: CP-281 dejó de estarlo. Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

**La mutación.** Este paso no cambia el código del sistema (solo agrega y completa pruebas): no hay mutantes que correr.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2198 (recorrido de CU-60) | pasa |
| CP-2199 (recorrido de CU-62) | pasa |
| CP-281 | pasa (antes, omitida) |
| Las de los 53 casos con el estado vacío | pasan, sin cambios |
