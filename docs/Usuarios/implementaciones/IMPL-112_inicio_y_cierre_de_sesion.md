# IMPL-112: el inicio y el cierre de sesión

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Paso 3 del plan del módulo: decisiones, pruebas, fase roja, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (10/11/2026): las decisiones y los casos, la caché en memoria en las pruebas, `primera_pantalla`, `views/tema.py`, dejar el botón Pedidos hasta su módulo, la plantilla propia de la ventana del cierre, los controles en `LoginForm`, la implementación y los casos agregados por la mutación |
| **Decisiones** | D-583 a D-593 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)); modifica D-247 |
| **Pruebas** | CP-1141 a CP-1162, nuevos; CP-471 ajustado (los nombres de los campos) |
| **Documentación** | CU-49, CU-50, R-10; un RNF nuevo (el bloqueo) |

---

## 1. Qué se resolvió

- **El inicio de sesión** con el correo y la contraseña, con sus mensajes: los datos obligatorios; "Las credenciales son inválidas." sin decir cuál falló; la cuenta pendiente y la dada de baja, solo con la contraseña correcta.
- **Adónde se va:** a la primera pantalla que el usuario puede ver, en el orden del menú. Sin roles, o con roles sin pantallas, a una pantalla con un mensaje para que se comunique con el gerente; su menú solo tiene "Cambiar tema" y "Cerrar sesión".
- **El bloqueo:** 5 intentos fallidos seguidos desde un dispositivo lo bloquean 5 minutos, con un aviso al gerente. Los otros dispositivos no se afectan.
- **El cierre con confirmación**, solo por POST, que lleva al inicio de sesión. Antes, cerrar desde una ventana mostraba por error "Su sesión venció".
- **Los avisos al gerente:** el inicio, el cierre, el bloqueo y la sesión vencida (una tarea cada 5 minutos, con la hora del vencimiento y la de la última actividad).
- **Las pantallas no se guardan en el navegador** (`no-store`): después de cerrar la sesión, el botón "Atrás" no muestra datos.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-583 | Alcance del paso 3. |
| D-584 | La pantalla y el formulario (`correo`, `contrasena`). |
| D-585 | Los mensajes del inicio de sesión. |
| D-586 | La primera pantalla que el usuario puede ver (modifica D-247). |
| D-587 | La pantalla sin pantallas y sus dos mensajes. |
| D-588 | El bloqueo por intentos fallidos, por dispositivo. |
| D-589 | El cierre con confirmación, solo por POST. |
| D-590 | Los avisos al gerente. |
| D-591 | El aviso de la sesión vencida. |
| D-592 | `Cache-Control: no-store`. |
| D-593 | Cómo se prueba (la caché de las pruebas en memoria). |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 28 fallan, 8 pasan. CP-471 ajustado a los campos nuevos. | [Pruebas_FRoja_Usuarios_2.md](../pruebas/Pruebas_FRoja_Usuarios_2.md) |
| Fase verde 3 | 2508 pasan, 2 fallan (Pedidos, esperado), 6 omitidas. | [Pruebas_FVerde_Usuarios_3.md](../pruebas/Pruebas_FVerde_Usuarios_3.md) |
| Mutación 3 | 42 de 46. | [Pruebas_Mutacion_Usuarios_3.md](../pruebas/Pruebas_Mutacion_Usuarios_3.md) |
| Fase verde 4 | **2510 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_4.md](../pruebas/Pruebas_FVerde_Usuarios_4.md) |
| Mutación 4 | 4 de 4: **46 de 46.** | [Pruebas_Mutacion_Usuarios_4.md](../pruebas/Pruebas_Mutacion_Usuarios_4.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/forms.py` | `LoginForm` (`correo`, `contrasena`): los datos obligatorios, las credenciales, la cuenta pendiente o dada de baja, y el bloqueo del dispositivo en la caché, con su aviso. |
| `apps/usuarios/servicios.py` | `primera_pantalla(usuario)`. |
| `apps/usuarios/views/` (reemplaza `views.py`) | `sesion.py`: `direccion_del_dispositivo`, el inicio de sesión, la pantalla sin pantallas, la ventana de la confirmación y el cierre. `tema.py`: `cambiar_tema`, sin cambios. `__init__.py` las reúne. |
| `apps/usuarios/urls.py` | `confirmar_cierre` (`/logout/confirmar/`) y `sin_rol` (`/sin-rol/`). |
| `apps/usuarios/tasks.py` (nuevo) | `avisar_sesiones_vencidas`. |
| `apps/comun/middleware.py` | `SinCacheMiddleware`. |
| `config/settings/base.py` | El middleware y la tarea cada 5 minutos. |
| `config/settings/pruebas.py` | La caché en memoria. |
| `templates/partials/sidebar.html` | "Cerrar sesión" abre la ventana de la confirmación. |
| Plantillas de usuarios | `login.html` (los campos y los mensajes), `sin_rol.html` y `partials/_modal_confirmar_cierre.html` (nuevas). |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: iniciar sesión (y con datos incorrectos), el bloqueo, el cierre con confirmación, el botón "Atrás" después de cerrar. Para la tarea de las sesiones vencidas hay que reiniciar Celery beat y el worker. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios3`.
- **CP-1148 y CP-1149 fallan** hasta que el módulo de pedidos ponga el botón detrás de su permiso. Entonces habrá que ocultar también el título del grupo "Operacion" cuando no tenga botones.
- **Al desplegar detrás de un proxy:** ajustar `direccion_del_dispositivo` (la dirección real viene en el encabezado que agrega el proxy).
- **Cambios para el TF:** en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
