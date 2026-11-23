# Pruebas — Fase roja 3 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2b, los logs de inventario y de descuentos (D-1145 a D-1151) |
| **Pruebas** | CP-2058 a CP-2069 (`apps/inventario/tests/test_auditoria.py`), CP-2070 a CP-2078 (`apps/descuentos/tests/test_auditoria.py`); CP-463, CP-465 y CP-466 adaptadas (`apps/inventario/tests/test_vistas_lotes.py`, D-1149) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_2.md](Pruebas_FRoja_Auditoria_2.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_inventario_descuentos.md](PRUEBAS_auditoria_inventario_descuentos.md)), la lista de las operaciones del documento del modelo sin el inicio y el fin de los descuentos por plazo (D-1146) y la fila de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 913 a 920, 22/11/2026). Las pruebas y la adaptación de las tres de lotes, aprobadas con los nombres de las partes de las instancias (respuesta 921). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/inventario/tests/test_auditoria.py apps/descuentos/tests/test_auditoria.py apps/inventario/tests/test_vistas_lotes.py`. El hook black pasa sin cambiar ningún archivo. La salida muestra el error &quot;Falló la operación Carga de lotes&quot;: es el que provoca a propósito CP-465 (la falla inesperada al guardar los lotes), no una falla de la corrida.

## 2. Resumen

- **Fallan 29:** 17 de inventario, las 9 de descuentos y las 3 de lotes adaptadas.
- **Pasan 61:** CP-2069 (si el log falla, la operación no se realiza: ya lo resuelve el paso 2a) y las otras 60 de lotes.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2058 a CP-2068 (17 pruebas) | falla | Las operaciones de inventario dejan su log sin instancias (desde el paso 2a); &quot;Modificación de lotes&quot; todavía no se registra (se registra como &quot;Carga de lotes&quot;). |
| CP-2070 a CP-2076 (7 pruebas) | falla | Las operaciones de descuentos dejan su log sin instancias. |
| CP-2077, CP-2078 | falla | La tarea de medianoche no registra el inicio ni el fin de los descuentos por expiración. |
| CP-463, CP-465, CP-466 | falla | La modificación de lotes del usuario todavía se anuncia como &quot;Carga de lotes&quot;. |
| CP-2069 | pasa | Ya implementado en el paso 2a. |
