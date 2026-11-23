# Pruebas — Fase roja 10 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 5, el contenido y el PDF del reporte (D-1205 a D-1213) |
| **Pruebas** | CP-2164 a CP-2175 (`apps/auditoria/tests/test_reporte_pdf.py`); CP-2115, CP-2117 y CP-2119, ajustadas por D-1212 (`apps/proveedores/tests/test_auditoria.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_9.md](Pruebas_FVerde_Auditoria_9.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_reporte_pdf.md](PRUEBAS_auditoria_reporte_pdf.md)), D-1168 y los casos CP-2115, CP-2117 y CP-2119 en [PRUEBAS_auditoria_proveedores_pedidos.md](PRUEBAS_auditoria_proveedores_pedidos.md), y dos filas de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 1028 a 1036). Las pruebas y sus nombres, aprobados (respuesta 1037). |

---

## 1. Ejecución

En el proyecto: `pytest apps/auditoria/tests/test_reporte_pdf.py` y `pytest apps/proveedores/tests/test_auditoria.py`. El hook black pasa sin cambiar ningún archivo.

**Las 12 pruebas del reporte no cargan y las 3 del catálogo fallan**, como se esperaba; las otras 11 pruebas de auditoría de proveedores pasan.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2164 a CP-2175 (12 pruebas) | no cargan | No existe el módulo del reporte: `No module named 'apps.auditoria.reporte'`. |
| CP-2115, CP-2117, CP-2119 | falla | Los logs del catálogo no guardan el proveedor: `KeyError: 'proveedor'`. |
