# Pruebas — Fase roja 11 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 7, la pantalla de los reportes (D-1214 a D-1222), hecho antes que el 6 (respuesta 1041 a) |
| **Pruebas** | CP-2176 a CP-2183 (`apps/auditoria/tests/test_vistas_reportes.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_10.md](Pruebas_FVerde_Auditoria_10.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_pantalla_reportes.md](PRUEBAS_auditoria_pantalla_reportes.md)) y la fila de CU-68 en la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 1049 a 1059). Las pruebas y sus nombres, aprobados (respuesta 1060). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/auditoria/tests/test_vistas_reportes.py`. El hook black pasa sin cambiar ningún archivo.

**8 fallan y ninguna pasa**, como se esperaba.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2176 a CP-2183 (8 pruebas) | falla | No existen las direcciones de los reportes: `NoReverseMatch` (`reportes`, `ver_reporte`, `pdf_reporte`, `descargar_reporte`). |
