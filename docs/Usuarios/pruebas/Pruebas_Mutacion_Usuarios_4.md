# Pruebas — Mutación 4 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: inicio y cierre de sesión (paso 3) |
| **Pruebas** | `apps/usuarios/tests/test_sesion.py` y `apps/comun/tests/test_sesion.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_3.md](Pruebas_Mutacion_Usuarios_3.md) y [Pruebas_FVerde_Usuarios_4.md](Pruebas_FVerde_Usuarios_4.md) |
| **Método** | Los 4 sobrevivientes de la mutación 3, con los casos aprobados por el autor (10/11/2026). |

---

## 1. Resultado

**4 de 4 detectados: en total, 46 de 46.**

| Mutante | Cambio | Prueba que lo detecta |
|---|---|---|
| F08 | Los campos vacíos cuentan como intento fallido | CP-1142 (no se informan credenciales inválidas) |
| F14 | Los fallos de todos los dispositivos se cuentan juntos | CP-1161 |
| F18 | La cuenta de los fallos vence a los 5 minutos | CP-1162 |
| V14 | La ventana de la confirmación del cierre sin sesión | CP-1157 (paso 4) |

## 2. Los casos agregados

| Caso | Cambio |
|---|---|
| CP-1142 | En los tres pasos, no se informa "Las credenciales son inválidas." |
| CP-1154 | 5 envíos de cada uno (sin el correo, la cuenta pendiente y la dada de baja). |
| CP-1157 | Paso 4: sin sesión, la ventana de la confirmación del cierre lleva al inicio de sesión. |
| CP-1161 (nuevo) | Los fallos de cada dispositivo se cuentan aparte. |
| CP-1162 (nuevo) | Los fallos se cuentan seguidos, sin importar el tiempo. |
