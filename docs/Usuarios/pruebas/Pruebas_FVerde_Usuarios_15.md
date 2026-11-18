# Pruebas — Fase verde 15 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: la confirmación del correo del registro (la tabla Registro) y la eliminación de `Usuario.registrar` |
| **Pruebas** | Todas las del proyecto; detalle de las del registro |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_11.md](Pruebas_FRoja_Usuarios_11.md) |
| **Cambio previo a esta ejecución** | El modelo `Registro`, la tarea que los vence, Aceptar con el correo de confirmación, la página del enlace, los mensajes del inicio de sesión y la migración `0005_registro` (aplicada también a la base real, con respaldo previo): ver IMPL-127. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2704** |
| Pasaron (`.`) | **2696** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

La implementación se verificó antes en una copia: `manage.py check` sin problemas, `makemigrations --check` sin cambios pendientes, los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1281 a CP-1285 (el modelo Registro) | PASÓ |
| CP-1286 a CP-1290 (la confirmación del correo) | PASÓ |
| CP-1169 a CP-1172, CP-1175 y CP-1278 (modificados) | PASÓ |
| CP-1096 (reescrito) y CP-1083 a CP-1097, CP-1100 y CP-1276 (con la nueva preparación) | PASÓ |

**Interpretación.** Antes pasaban 2677; se suman las ejecuciones nuevas del modelo y de las pantallas. Las pruebas de confirmar, rechazar, modificar los roles y dar de baja siguen pasando con las cuentas pendientes creadas de la nueva forma.
