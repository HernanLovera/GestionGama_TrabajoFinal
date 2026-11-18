# Pruebas — Fase roja 2 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: inicio y cierre de sesión (paso 3) |
| **Pruebas** | CP-1141 a CP-1160 (`apps/usuarios/tests/test_sesion.py`) y CP-470/471 (`apps/comun/tests/test_sesion.py`) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-583 a D-593) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (10/11/2026). |
| **Comando** | `pytest` de esos dos archivos, en una copia del proyecto igual a él, con la caché de las pruebas en memoria |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 28 |
| Pasan | 8 |

## 2. Por qué fallan

| Caso | Por qué |
|---|---|
| CP-1141 a CP-1147 | El formulario todavía usa los campos viejos (`email`, `password`) y los mensajes viejos; siempre lleva al inventario; no avisa al gerente. |
| CP-1148 a CP-1150 | No existe la pantalla sin pantallas. |
| CP-1151 a CP-1154 | No hay bloqueo por intentos fallidos. |
| CP-1155 | No existe la ventana de la confirmación del cierre. |
| CP-1156 | El cierre no avisa al gerente y, pedido desde una ventana, lleva al inicio de sesión con el aviso "Su sesión venció" (un error real del sistema). |
| CP-1158, CP-1159 | No existe la tarea de las sesiones vencidas. |
| CP-1160 | Las pantallas no llevan `Cache-Control: no-store`. |
| CP-471 | Envía los campos nuevos del formulario (`correo`, `contrasena`). |

**Las que pasan:** las 7 que ya existían de la sesión (CP-467 a CP-470) y CP-1157, porque el cierre ya era solo por POST.

**Ajuste de una prueba existente.** CP-471 enviaba el inicio de sesión con los campos `email` y `password`; se cambiaron a `correo` y `contrasena` (D-584). Lo que espera no cambió.
