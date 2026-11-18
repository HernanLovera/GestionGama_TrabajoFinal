# Pruebas — Fase roja 10 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: la contraseña no vuelve en la confirmación del registro (D-677) |
| **Pruebas** | CP-1278, nuevo, y CP-1169 a CP-1172 y CP-1175 con Aceptar enviando las dos contraseñas de la pantalla (`apps/usuarios/tests/test_registro.py`) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-677) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest apps/usuarios/tests/test_registro.py`, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 1 (CP-1278) |
| Pasan | 13 |

## 2. Por qué falla

| Prueba | Por qué |
|---|---|
| CP-1278 | La ventana de confirmación lleva la contraseña y su confirmación escritas en la copia oculta (`<input type="hidden" name="contrasena_usuario" value="Ferre#2026">`), y Aceptar no incluye los campos de la pantalla. |

## 3. Por qué pasan las demás

Las pruebas de Aceptar ahora envían la copia y, aparte, las dos contraseñas, como lo hará el navegador. Con el sistema de antes, la copia ya traía las contraseñas y las que se envían aparte las reemplazan con el mismo valor, así que el resultado no cambia. Quedan como protección: después del cambio tienen que seguir pasando.
