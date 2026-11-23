# Pruebas — Fase roja 14 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 9, los recorridos completos (D-1237), y CP-281 de inventario |
| **Pruebas** | CP-2198 (`apps/auditoria/tests/test_generar_reporte.py`), CP-2199 (`apps/auditoria/tests/test_vistas_reportes.py`) y CP-281 (`apps/inventario/tests/test_vistas_baja_producto.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_13.md](Pruebas_FVerde_Auditoria_13.md) |
| **Cambios en el proyecto** | Aprobados por el autor (respuestas 1077 a 1082): D-1237 y CP-2199 en [PRUEBAS_auditoria_pantalla_reportes.md](PRUEBAS_auditoria_pantalla_reportes.md); CP-2198 en [PRUEBAS_auditoria_generar_reporte.md](PRUEBAS_auditoria_generar_reporte.md); CP-281 completo en `docs/Inventario/pruebas/PRUEBAS_inventario_pantallas.md`; el estado &quot;Aprobada&quot; de 53 casos que lo tenían vacío (CP-1636 a CP-1659, CP-1681 a CP-1697 y CP-1710 a CP-1721); y CP-2198 y CP-2199 en `Extras/Casos_recorrido_por_CU.md`. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: las tres pruebas.

**Las tres pasan sin agregar código**, como corresponde a este paso: los recorridos y CP-281 verifican lo que el sistema ya hace. La &quot;roja&quot; de CP-281 es que, hasta ahora, estaba omitida (`skip`) y sin datos ni verificaciones: era la única prueba omitida de la suite. Los 53 estados vacíos se revisaron antes de marcarlos: sus pruebas existen y pasan (62 pruebas, con las parametrizadas).

**La base de prueba reusada.** Una primera corrida en el proyecto, reusando la base de prueba, dio las tres fallando (el empleado sin el permiso de la baja; la gerente sin el reporte): una corrida anterior con pruebas transaccionales había vaciado las tablas, también los roles y los permisos que cargan las migraciones. Creando la base, pasan; la fase verde la crea.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2198, CP-2199 | pasan | Recorren lo que ya hacen las pantallas (pasos 6 y 7). |
| CP-281 | pasa | Ya no está omitida; con los módulos reales, la baja funciona como dice su caso. |
