# Pruebas — Fase verde 14 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: la contraseña no vuelve en la confirmación del registro (D-677) |
| **Pruebas** | Todas las del proyecto; detalle de las del registro |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_10.md](Pruebas_FRoja_Usuarios_10.md) |
| **Cambio previo a esta ejecución** | La copia oculta de la ventana sin las contraseñas y Aceptar con `hx-include` de los dos campos de la pantalla, aprobados por el autor: ver IMPL-124. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2686** |
| Pasaron (`.`) | **2678** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

La implementación se verificó antes en una copia: `manage.py check` sin problemas, `makemigrations --check` sin cambios (no toca la base), los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1278 | PASÓ |
| CP-1169 a CP-1172 y CP-1175 (Aceptar con las contraseñas de la pantalla) | PASÓ |

**Esperado corregido en la copia.** La primera ejecución de CP-1278 con la implementación falló porque la prueba pedía que los campos ocultos de la ventana fueran exactamente los seis datos, y la ventana lleva además el campo de seguridad que Django agrega a todo formulario (`csrfmiddlewaretoken`). El sistema hacía lo correcto: se corrigió lo esperado para no contar ese campo. Con el sistema anterior la prueba sigue fallando, por la contraseña escrita en la ventana.

**Interpretación.** Antes pasaban 2677; se suma CP-1278.
