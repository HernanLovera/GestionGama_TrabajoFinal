# Pruebas — Fase roja 5 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2d, los logs de usuarios y de roles (D-1159 a D-1166) |
| **Pruebas** | CP-2098 a CP-2110 (`apps/usuarios/tests/test_auditoria.py`), CP-2111 a CP-2113 (`apps/roles/tests/test_auditoria.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_4.md](Pruebas_FVerde_Auditoria_4.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_usuarios_roles.md](PRUEBAS_auditoria_usuarios_roles.md)) y la fila de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 953 a 962, 22/11/2026). Las pruebas y sus nombres, aprobados (respuesta 963). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/usuarios/tests/test_auditoria.py apps/roles/tests/test_auditoria.py`. El hook black pasa sin cambiar ningún archivo.

**16 fallan y ninguna pasa**, como se esperaba.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2098, CP-2099 | falla | La solicitud de registro no deja log; si el log falla, el registro queda igual. |
| CP-2100, CP-2101 | falla | La confirmación del correo no deja log; si el log falla, la cuenta se crea igual. |
| CP-2102 | falla | El registro con Google deja su log sin instancias; el vencimiento del registro con el mismo correo no deja log. |
| CP-2103, CP-2104 | falla | Los vencimientos de los registros no dejan log y se hacen todos juntos. |
| CP-2105 a CP-2110 | falla | Las operaciones de los usuarios dejan su log sin instancias (desde el paso 2a). |
| CP-2111 a CP-2113 | falla | Las operaciones de los roles dejan su log sin instancias (desde el paso 2a). |
