# Pruebas — Fase verde 19 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: el diseño de Mi cuenta (D-698) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1265, CP-1266 y CP-1303 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_13.md](Pruebas_FRoja_Usuarios_13.md) |
| **Cambio previo a esta ejecución** | La ventana de Mi cuenta con el diseño nuevo, sus estilos y los comentarios de GitHub y X quitados del inicio de sesión; después, los dos arreglos que pidió el autor al verla (los estilos en `modales.css` y la ventana del formulario sin la X): ver IMPL-129. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Con el diseño | Con los dos arreglos |
|---|---|---|
| Casos ejecutados | **2723** | **2723** |
| Pasaron (`.`) | **2715** | **2715** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) | **2** (los mismos) |
| Omitidas (`s`) | **6** | **6** |

`manage.py check` sin problemas en las dos ejecuciones.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1265 (la consulta, con el diseño nuevo) | PASÓ |
| CP-1266 (sin roles) | PASÓ |
| CP-1303 (las pestañas) | PASÓ |

**Interpretación.** Antes pasaban 2714; se suma CP-1303. Los dos arreglos no cambian ninguna prueba (por decisión del autor, no se agregaron casos para ellos): solo los estilos y la plantilla del formulario.
