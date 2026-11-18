# Pruebas — Mutación 16 — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: los avisos del inicio de sesión, con un formulario (D-676) |
| **Pruebas** | `apps/usuarios/tests/test_sesion.py`, `apps/comun/tests/test_sesion.py` y `apps/usuarios/tests/test_registro.py` (sin CP-1148 y CP-1149, que fallan a propósito) |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_13.md](Pruebas_FVerde_Usuarios_13.md) |
| **Método** | Los mutantes de la mutación 15, ajustados a los campos con `strip=False`, más uno para el registro; en tres copias en paralelo. |

---

## 1. Resultado

**13 de 13 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| Los valores del formulario | S01 a S06 | 6 |
| Quitar los espacios de los extremos: en la sesión vencida (S07) y en el registro (S08, nuevo) | S07, S08 | 2: los detectan los valores con espacios del paso 5 de CP-1277 |
| La vista | V01 a V05 | 5 |
