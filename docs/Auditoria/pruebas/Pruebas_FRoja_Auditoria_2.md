# Pruebas — Fase roja 2 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2a, cómo se registran las operaciones (D-1136 a D-1144) |
| **Pruebas** | CP-2049 a CP-2056 (`apps/auditoria/tests/test_registro.py`); CP-128 a CP-131 adaptadas (`apps/comun/tests/test_operaciones.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_1.md](Pruebas_FRoja_Auditoria_1.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md)) y la fila de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 896 a 907, 22/11/2026). Las pruebas, aprobadas con sus nombres (respuesta 908): las nuevas de auditoría y la adaptación de CP-128 a CP-131, que ahora usan la base y, donde la operación se realiza, un usuario real, porque `ejecutar_operacion` guarda el log en la base (D-1144). |

---

## 1. Ejecución

En el proyecto: `pytest apps/auditoria apps/comun`, y las demás aparte, sin `test_registro.py`. El hook black pasa con las pruebas.

## 2. Resumen

- **Las 10 pruebas nuevas no cargan:** `ModuleNotFoundError: No module named 'apps.auditoria.servicios'`.
- Sin ellas, las 14 del modelo de auditoría y las de `apps/comun` pasan: 42 pruebas, entre ellas CP-128 a CP-131 adaptadas, con el código actual.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2049 a CP-2056 (10 pruebas) | no carga | `test_registro.py` importa `OPERACIONES`, `instancia` y `registrar_log` de `apps.auditoria.servicios`, que no existe. |
| CP-128 a CP-131 | pasa | Adaptadas al funcionamiento final; con el código actual también pasan. |
