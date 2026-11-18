# Pruebas — Fase roja 8 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: Mi cuenta (paso 9) |
| **Pruebas** | CP-1264 a CP-1275 (`apps/usuarios/tests/test_mi_cuenta.py`); después, CP-1276 (`apps/usuarios/tests/test_models.py`) y el paso 3 de CP-1268 |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-666 a D-674) y [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (D-675) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de esos archivos, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 12 |
| Pasan | 0 |

## 2. Por qué fallan

Todas fallan porque no existen las direcciones de Mi cuenta: `usuarios:mi_cuenta`, `usuarios:editar_mi_cuenta`, `usuarios:confirmar_mi_cuenta`, `usuarios:volver_mi_cuenta` y `usuarios:aplicar_mi_cuenta`. Falta implementar todo lo del paso.

## 3. La corrección del DNI y el teléfono demasiado largos (D-675)

La mutación 13 agregó, con la aprobación del autor, el paso 3 de CP-1268 (un teléfono de 21 dígitos). Ese paso falló **con el sistema sin mutar**: además del mensaje del formato, el modelo informaba el mensaje genérico de Django del tope de la columna ("Asegúrese de que este valor tenga como máximo 20 caracteres (tiene 21)."). Lo mismo pasaba con el DNI y en el registro. El autor decidió corregirlo en el modelo (D-675) y se agregó CP-1276.

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-1268 (paso 3) | Falla | El teléfono de 21 dígitos informa dos mensajes. |
| CP-1276 | Falla | El DNI de 16 dígitos y el teléfono de 21 informan además el tope de la columna, al registrar y al modificar. |
