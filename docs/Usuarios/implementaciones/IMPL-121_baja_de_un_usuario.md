# IMPL-121: la baja de un usuario

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Paso 8 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: el mensaje de no darse de baja a sí mismo, la confirmación con la contraseña (de la documentación) y sus mensajes, los textos del correo, las decisiones y los casos, un formulario de la contraseña propio de usuarios, las funciones `usuario_a_dar_de_baja` y `cerrar_sesiones`, el cambio de nombre de la función del correo, las vistas, la etiqueta corregida de la ventana común, la implementación (sujeta a no violar las pautas de seguridad) y el registro de B09 como no cubierto |
| **Decisiones** | D-658 a D-665 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1254 a CP-1263, nuevos |
| **Documentación** | CU-44, CO-52, CO-53, RF-18 |

---

## 1. Qué se resolvió

- **El botón "Dar de baja usuario"** de los usuarios activos que no son el gerente pide la confirmación: "¿Está seguro de que quiere dar de baja a Juan Pérez (30.123.456)?", "El usuario perderá el acceso al sistema de forma inmediata." y el campo "Confirmar contraseña".
- **La contraseña del gerente** la controla un formulario: incorrecta, "La contraseña es incorrecta."; vacía, "La contraseña es obligatoria."; en los dos casos vuelve la confirmación sin dar de baja nada.
- **Con la contraseña correcta**, se da de baja la cuenta (conservando sus datos y sus roles), se cierran todas sus sesiones abiertas (la próxima pantalla lo lleva al inicio de sesión, y si intenta entrar, "Su cuenta ya no está activa."), se le envía el correo "Desactivación de tu cuenta en Gama", se muestra "Usuario "Juan Pérez" dado de baja con éxito." y se anuncia "Baja de usuario". Si el correo no sale, la baja queda hecha y la pantalla lo avisa.
- **Lo que no se puede:** darse de baja a sí mismo ("No puede darse de baja a sí mismo."), un usuario que no está activo, uno que no existe y quien no es el gerente reciben la ventana de aviso.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-658 | Alcance del paso 8. |
| D-659 | No darse de baja a sí mismo. |
| D-660 | La confirmación. |
| D-661 | La contraseña. |
| D-662 | Aceptar y el cierre de las sesiones. |
| D-663 | El correo al usuario. |
| D-664 | Los usuarios que no se dan de baja y el acceso. |
| D-665 | Nombres y cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 10 fallan, ninguna pasa. | [Pruebas_FRoja_Usuarios_7.md](../pruebas/Pruebas_FRoja_Usuarios_7.md) |
| Fase verde 9 | **2652 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_9.md](../pruebas/Pruebas_FVerde_Usuarios_9.md) |
| Mutación 12 | **23 de 24; B09 no cubierto por decisión del autor.** | [Pruebas_Mutacion_Usuarios_12.md](../pruebas/Pruebas_Mutacion_Usuarios_12.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/forms.py` | `ConfirmacionContrasenaForm`, propio de usuarios (como el de inventario). |
| `apps/usuarios/servicios.py` | `cerrar_sesiones(usuario)`. |
| `apps/usuarios/views/usuarios.py` | `usuario_a_dar_de_baja`, `baja_usuario` y `aplicar_baja_usuario`; `enviar_correo_al_solicitante` pasa a llamarse `enviar_correo_al_usuario` (la usan los pasos 6 y 8). |
| `apps/usuarios/urls.py` | Las dos direcciones `usuarios/<id>/baja/…`. |
| `usuarios/partials/_tabla_usuarios.html` | "Dar de baja usuario" pide la confirmación. |
| `inventario/partials/_modal_confirmar.html` | La etiqueta "Confirmar contraseña:" (decía "contrasena"); se ve también en la fórmula. |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| Pautas de seguridad del autor | Revisadas antes de aplicar: sin violaciones. El único punto abierto es que no hay límite de intentos de contraseña, por decisión del autor (D-661, como en la fórmula). |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: la confirmación con la contraseña; que el usuario dado de baja, con la sesión abierta en otro navegador, quede afuera en su próxima acción; el correo. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios8`.
- **B09 queda sin prueba**, como los anteriores de dos conexiones al mismo tiempo.
- **Cambios para el TF:** CU-44 (los textos de la confirmación, del correo y de los mensajes), en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
