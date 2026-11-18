# Pruebas — Fase verde 13 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: los avisos del inicio de sesión, con un formulario (D-676) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1277 |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_15.md](Pruebas_Mutacion_Usuarios_15.md) |
| **Cambio previo a esta ejecución** | Los valores con espacios agregados al paso 5 de CP-1277 y `strip=False` en los dos campos de `AvisosLoginForm`, aprobados por el autor: ver IMPL-123. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2685** |
| Pasaron (`.`) | **2677** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

Antes de aplicarlo, los dos valores con espacios fallaron en una copia con el formulario sin cambiar (mostraban el aviso), y pasaron con `strip=False`. `manage.py check` sin problemas, `makemigrations --check` sin cambios y los hooks de pre-commit pasan.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1277 (pasos 1 a 6, con los valores con espacios, 11 ejecuciones) | PASÓ |
| CP-1277 (paso 7) | PASÓ |

**Interpretación.** Antes pasaban 2675; se suman las 2 ejecuciones de los valores con espacios.
