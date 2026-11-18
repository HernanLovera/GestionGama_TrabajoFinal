# IMPL-129: El diseño de Mi cuenta

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Diseño entregado por el autor (imagen) para la ventana de Mi cuenta: decisión, pruebas, fase roja, implementación (fase verde) y verificación por mutación; y dos arreglos pedidos por el autor al verla |
| **Aprobado por** | Autor del proyecto: el diseño, "Modificar datos" abajo a la derecha y la X en lugar de "Cerrar", el formulario sin cambios, la pestaña "Configuración" vacía, el botón "Vincular cuenta de Google" visible y sin acción, el teléfono tal cual, los nombres de las reglas y de la función de las pestañas, quitar los comentarios de GitHub y X del inicio de sesión, y los dos arreglos (sin pruebas nuevas, por decisión del autor) |
| **Decisiones** | D-698, que modifica D-668 en cómo se muestra (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1265 y CP-1266, modificados; CP-1303, nuevo |
| **Documentación** | Ninguna del TF |

---

## 1. Qué se resolvió

- **La ventana de Mi cuenta tiene el diseño de la imagen:** más ancha, con el título y la X; las pestañas "Mi cuenta" y "Configuración" (vacía por ahora); la cabecera con el círculo, el nombre y el botón "Vincular cuenta de Google" (sin acción hasta el paso de la vinculación); los datos en dos columnas, cada uno en su recuadro con el borde dorado; los roles en filas; y "Modificar datos" abajo a la derecha.
- **El inicio de sesión** ya no tiene los comentarios sobre los botones de GitHub y X (los botones ya no estaban).
- **Arreglo 1, los estilos:** al principio se pusieron en `usuarios.css`, que solo cargan las pantallas de usuarios y de roles; como Mi cuenta se abre desde el menú en cualquier pantalla, en las demás la ventana salía sin estilos. Se pasaron a `modales.css`, que se carga en todas.
- **Arreglo 2, el formulario:** la ventana "Modificar mis datos" tenía una X que no estaba en D-669 (se agregó en el paso 9); se quitó: solo tiene "Confirmar" y "Cancelar".

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja 13 | Fallan CP-1265, CP-1266 y CP-1303; pasan los otros 10 de Mi cuenta. | [Pruebas_FRoja_Usuarios_13.md](../pruebas/Pruebas_FRoja_Usuarios_13.md) |
| Fase verde 19 | **2715 pasan, 2 fallan (Pedidos, esperado), 6 omitidas**, con el diseño y con los dos arreglos. | [Pruebas_FVerde_Usuarios_19.md](../pruebas/Pruebas_FVerde_Usuarios_19.md) |
| Mutación 22 | **12 de 12.** | [Pruebas_Mutacion_Usuarios_22.md](../pruebas/Pruebas_Mutacion_Usuarios_22.md) |

## 3. Qué se implementó

| Archivo | Cambio |
|---|---|
| `usuarios/partials/_modal_mi_cuenta.html` | La ventana con el diseño nuevo y la función `mostrarPestanaMiCuenta`. |
| `static/css/modales.css` | Las reglas `mi-cuenta-*` (con los colores del tema y el ajuste para pantallas chicas). |
| `static/css/usuarios.css` | Sin cambios al final (las reglas pasaron a `modales.css`). |
| `usuarios/partials/_modal_editar_mi_cuenta.html` | Sin la X. |
| `usuarios/login.html` y `static/css/login.css` | Sin los comentarios de GitHub y X. |
| `apps/usuarios/tests/test_mi_cuenta.py` | CP-1265 y CP-1266 con el diseño nuevo; CP-1303. |

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black) | Pasan. |
| `pytest` | Ver la sección 2. |
| Verificación manual | A cargo del autor: la ventana en el tema oscuro y en el claro, desde distintas pantallas; el cambio de pestañas; la ventana angosta; y que "Modificar mis datos" no tenga la X. |

## 5. Para tener en cuenta

- **Las pruebas no controlan los estilos:** el arreglo 1 no lo detectó ninguna prueba. El autor decidió no agregar una prueba para eso.
- **Respaldos:** en `scratchpad/respaldo_diseno_mi_cuenta` (`codigo`, antes del diseño; `arreglo`, antes de los dos arreglos).
