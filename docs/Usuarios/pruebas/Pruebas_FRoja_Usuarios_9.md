# Pruebas — Fase roja 9 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: los avisos del inicio de sesión, con un formulario |
| **Pruebas** | CP-1277 (`apps/usuarios/tests/test_sesion.py`, clase `TestLosAvisosDelInicioDeSesion`) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-676) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest apps/usuarios/tests/test_sesion.py apps/comun/tests/test_sesion.py`, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan (CP-1277) | 4 |
| Pasan (CP-1277) | 6 |
| Fallan a propósito (CP-1148 y CP-1149, el botón Pedidos) | 2 |
| Pasan (el resto de los dos archivos) | 36 |

## 2. Por qué fallan

| Prueba | Por qué |
|---|---|
| CP-1277 paso 5 (`?sesion_vencida=` y `?sesion_vencida=hola`) | La vista muestra el aviso de la sesión vencida con cualquier valor de la marca, también vacío. |
| CP-1277 paso 6 (`?sesion_vencida=%00` y `?sesion_vencida=1&registro=%00`) | La vista no controla los valores: con el carácter nulo en la marca, o junto a `sesion_vencida=1`, muestra el aviso. |

## 3. Por qué pasan las demás

Los pasos 1 a 4, `?registro=otro` y el paso 7 describen lo que la pantalla ya hacía y que D-676 mantiene: el aviso con el valor exacto, el mensaje del registro solo con `pendiente`, los dos a la vez, ninguno sin marcas y ninguno al enviar el formulario. Quedan como protección para la implementación.
