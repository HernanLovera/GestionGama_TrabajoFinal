# IMPL-122: Mi cuenta

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Paso 9 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde), verificación por mutación y la corrección del modelo que encontró |
| **Aprobado por** | Autor del proyecto: los datos que se modifican (los mismos para todos), el botón en el nombre del menú, la ventana y el formulario con sus textos, la confirmación, los mensajes en las pantallas sin pantallas y sin acceso, los nombres (`views/cuenta.py`, las cinco direcciones, `DatosPropiosForm` y las dos plantillas), las reglas nuevas de `sidebar.css`, la implementación, los pasos agregados a CP-1268 y CP-1269, la corrección del modelo (`clean_fields`, D-675, CP-1276) y el registro de A08 como no cubierto |
| **Decisiones** | D-666 a D-674 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) y D-675 (en [PRUEBAS_usuarios_modelos.md](../pruebas/PRUEBAS_usuarios_modelos.md)) |
| **Pruebas** | CP-1264 a CP-1276, nuevos |
| **Documentación** | CU-45, CU-43, CO-51, CO-54, RF-18 |

---

## 1. Qué se resolvió

- **Mi cuenta** se abre haciendo clic sobre el nombre del usuario en el menú lateral (texto de ayuda "Mi cuenta"), desde cualquier pantalla, también la sin pantallas y la de sin acceso.
- **La consulta** muestra nombre, apellido, DNI con puntos, correo, teléfono, dirección y roles ("Sin roles asignados." si no tiene), sin la contraseña, con "Modificar datos" y "Cerrar".
- **Cada usuario, también el gerente, modifica solo su nombre, apellido, teléfono y dirección** ("Modificar mis datos"); el DNI, el correo y la contraseña no se modifican. Los errores se muestran cada uno debajo de su dato. La cuenta es siempre la de la sesión: nadie puede abrir ni modificar la de otro.
- **La confirmación** ("¿Está seguro de que quiere modificar sus datos?") lista los datos nuevos. Cancelar vuelve al formulario y Aceptar guarda, recarga la pantalla con "Datos de la cuenta modificados con éxito." y anuncia "Modificación de usuario".
- **Las pantallas sin pantallas y sin acceso** ahora muestran los mensajes.
- **El DNI y el teléfono demasiado largos** informan solo el mensaje de su formato, también en el registro (antes se sumaba el mensaje genérico de Django del tope de la columna).

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-666 | Alcance: los datos que se modifican y la cuenta de la sesión. |
| D-667 | Cómo se abre: el nombre del menú. |
| D-668 | La consulta. |
| D-669 | El formulario. |
| D-670 | La confirmación. |
| D-671 | Aceptar. |
| D-672 | Los mensajes en las pantallas sin pantallas y sin acceso. |
| D-673 | La cuenta que ya no está activa y el acceso. |
| D-674 | Nombres y cómo se prueba. |
| D-675 | El DNI y el teléfono demasiado largos (en el modelo). |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja 8 | 12 fallan, ninguna pasa; después, CP-1268 (paso 3) y CP-1276 fallan con el sistema sin mutar. | [Pruebas_FRoja_Usuarios_8.md](../pruebas/Pruebas_FRoja_Usuarios_8.md) |
| Fase verde 10 | **2664 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_10.md](../pruebas/Pruebas_FVerde_Usuarios_10.md) |
| Mutación 13 | 27 de 30: E06 y C04 se cierran con pasos nuevos; A08 no cubierto. | [Pruebas_Mutacion_Usuarios_13.md](../pruebas/Pruebas_Mutacion_Usuarios_13.md) |
| Fase verde 11 | **2665 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_11.md](../pruebas/Pruebas_FVerde_Usuarios_11.md) |
| Mutación 14 | **32 de 33; A08 no cubierto por decisión del autor.** | [Pruebas_Mutacion_Usuarios_14.md](../pruebas/Pruebas_Mutacion_Usuarios_14.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/forms.py` | `DatosPropiosForm`: los cuatro datos, con las reglas, los mensajes y las ayudas del usuario (como el formulario de clientes). |
| `apps/usuarios/views/cuenta.py` (nuevo) | `mi_cuenta`, `editar_mi_cuenta`, `confirmar_mi_cuenta`, `volver_mi_cuenta` y `aplicar_mi_cuenta`. |
| `apps/usuarios/views/__init__.py` | Importa las vistas de `cuenta.py`. |
| `apps/usuarios/urls.py` | Las cinco direcciones `mi-cuenta/…`, sin id. |
| `usuarios/partials/_modal_mi_cuenta.html` (nuevo) | La consulta. |
| `usuarios/partials/_modal_editar_mi_cuenta.html` (nuevo) | El formulario, con cada error debajo de su dato. |
| `templates/partials/sidebar.html` | El bloque del nombre pasa a ser el botón de Mi cuenta (sus datos van en `span`). |
| `static/css/sidebar.css` | El botón del nombre sin el aspecto de un botón, el borde de color al pasar el mouse y `display: block` en sus datos. |
| `usuarios/sin_rol.html` y `templates/sin_acceso.html` | El bloque de mensajes, arriba del aviso. |
| `apps/usuarios/models.py` | `clean_fields`: en el DNI y el teléfono, si el formato falla, no se informa además el tope de la columna. |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| Pautas de seguridad del autor | Revisadas antes de aplicar: los datos con el formulario y su `cleaned_data`, la cuenta tomada de la sesión, el acceso controlado en el servidor y los datos ocultos controlados otra vez en Cancelar y en Aceptar. Sin violaciones. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: el clic en el nombre (con el menú abierto y cerrado), la consulta, el formulario con errores, la confirmación, el nombre nuevo en el menú y el mensaje en la pantalla sin pantallas. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios9`.
- **A08 queda sin prueba**, como los anteriores de dos conexiones al mismo tiempo.
- **Clientes** tiene el mismo armado del DNI y el teléfono que corrigió D-675: queda pendiente, con su propia decisión.
- **Cambios para el TF:** CU-43 y RF-18 (todos modifican nombre, apellido, teléfono y dirección de su propia cuenta) y CU-45 (cómo se abre Mi cuenta), en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
