# Pruebas — Fase roja 11 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: la confirmación del correo del registro (la tabla Registro) y la eliminación de `Usuario.registrar` |
| **Pruebas** | Nuevas: CP-1281 a CP-1285 (`test_models.py`) y CP-1286 a CP-1290 (`test_registro.py`). Modificadas: CP-1169 a CP-1172, CP-1175 y CP-1278 (`test_registro.py`); CP-1096 reescrito y CP-1083 a CP-1097, CP-1100 y CP-1276 con la nueva preparación (`test_models.py`); las cuentas pendientes de preparación de `test_baja_usuario.py`, `test_modificar_roles.py` y `test_confirmar_registro.py` |
| **Documento de pruebas** | [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (D-680 a D-684) y [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-685 a D-689) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest apps/usuarios/tests`, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Archivos o ejecuciones |
|---|---|
| No cargan | 3 archivos: `test_models.py`, `test_registro.py` y `test_confirmar_registro.py` |
| Pasan (los demás archivos de usuarios) | 139 |
| Fallan a propósito (CP-1148 y CP-1149, el botón Pedidos) | 2 |

## 2. Por qué fallan

Los tres archivos no cargan porque no existen el modelo `Registro` (`ImportError: cannot import name 'Registro' from 'apps.usuarios.models'`) ni la tarea `vencer_registros`: falta implementar todo el paso. Sus pruebas (las nuevas, las modificadas y las que cambian su preparación) quedan sin ejecutar hasta entonces.

## 3. Por qué pasan las demás

`test_baja_usuario.py` y `test_modificar_roles.py` ya crean la cuenta pendiente de María con el ayudante de D-579 en lugar de `Usuario.registrar`, y siguen pasando: el cambio es solo de preparación.

## 4. Un esperado corregido durante la implementación

En la copia, con la implementación, CP-1282 falló en su última comprobación: esperaba que no hubiera ninguna cuenta de usuario, pero la precondición crea la cuenta dada de baja de Ana López. El sistema hacía lo correcto (no se dio de alta ninguna cuenta nueva): se corrigió lo esperado a una sola cuenta, la de Ana.
