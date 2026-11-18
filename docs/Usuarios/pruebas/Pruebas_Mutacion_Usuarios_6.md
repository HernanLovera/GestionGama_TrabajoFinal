# Pruebas — Mutación 6 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el registro (paso 4) |
| **Pruebas** | `apps/usuarios/tests/test_registro.py` y `apps/usuarios/tests/test_models.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_5.md](Pruebas_Mutacion_Usuarios_5.md) |
| **Método** | El sobreviviente R05, con el paso agregado a CP-1167 (aprobado por el autor, 10/11/2026). |

---

## 1. Resultado

**R05 detectado (CP-1167, paso 4): en total, 29 de 30, y K03 equivalente.**

| Caso | Cambio |
|---|---|
| CP-1167 | Paso 4: con la contraseña "Ferre#2026" y la confirmación "ferre#2026", se informa "Las contraseñas no coinciden." |
