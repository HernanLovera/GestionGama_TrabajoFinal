# IMPL-124: La contraseña no vuelve en la confirmación del registro

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Corrección de la revisión del 11/11/2026 (la contraseña viajaba en la copia oculta): decisión, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: la opción de tomar las contraseñas del formulario de la pantalla (en lugar de guardarlas en la sesión o dejarlo como estaba), D-677, CP-1278, el ajuste de CP-1170 y de las pruebas que simulan Aceptar, y la implementación |
| **Decisiones** | D-677, que corrige D-597 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1278, nuevo; CP-1170 ajustado (paso 3) |
| **Documentación** | Ninguna del TF: corrige cómo está hecha la confirmación, no lo que hace el sistema (CU-47) |

---

## 1. Qué se resolvió

- **El servidor ya no escribe la contraseña en ninguna página.** La ventana de confirmación del registro llevaba una copia oculta de todos los datos, con la contraseña y su confirmación escritas tal cual (`value="…"`): cualquiera que mirara el código de la página podía leerlas. Ahora la copia lleva solo nombre, apellido, DNI, teléfono, dirección y correo.
- **Aceptar toma las dos contraseñas del formulario de la pantalla**, que sigue detrás de la ventana con lo escrito (`hx-include`). El servidor controla todo otra vez, como antes: si llegan vacías o distintas, vuelve el formulario con el error y no se registra nada.
- Se descartó guardar los datos en la sesión entre Registrar y Aceptar: la contraseña quedaría sin encriptar en la tabla de sesiones de la base.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja 10 | Falla CP-1278 (la contraseña en la ventana); las otras 13 del registro pasan. | [Pruebas_FRoja_Usuarios_10.md](../pruebas/Pruebas_FRoja_Usuarios_10.md) |
| Fase verde 14 | **2678 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** Con un esperado de CP-1278 corregido en la copia (el campo de seguridad de Django). | [Pruebas_FVerde_Usuarios_14.md](../pruebas/Pruebas_FVerde_Usuarios_14.md) |
| Mutación 17 | **8 de 8.** | [Pruebas_Mutacion_Usuarios_17.md](../pruebas/Pruebas_Mutacion_Usuarios_17.md) |

## 3. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/views/registro.py` | `confirmar_registro` pasa a la ventana los datos validados sin `contrasena_usuario` ni `confirmacion_contrasena`. `aplicar_registro` no cambia. |
| `usuarios/partials/_modal_confirmar_registro.html` | El formulario de Aceptar incluye `#id_contrasena_usuario` y `#id_confirmacion_contrasena` de la pantalla (`hx-include`; el htmx del proyecto acepta la lista separada por comas). |
| `apps/usuarios/tests/test_registro.py` | CP-1278; el ayudante `aceptar` envía, como el navegador, las dos contraseñas de la pantalla (por defecto, las correctas); CP-1170 cambia la confirmación de la pantalla en el paso 3. |

Sin cambios en la base de datos.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| Pautas de seguridad del autor | Aceptar sigue controlando todos los datos con `RegistroForm` y su `cleaned_data`; la contraseña no se escribe en la página ni se guarda fuera de la cuenta. Sin violaciones. |
| `pytest` | Ver la sección 2. |
| Verificación manual | A cargo del autor: registrarse de punta a punta (Registrar, Aceptar y el mensaje en el inicio de sesión) y, con la ventana abierta, mirar el código de la página (F12): no debe aparecer la contraseña en la ventana. |

## 5. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_sesion_form` (`registro.py`, `_modal_confirmar_registro.html`, `tests/test_registro.py`, el documento de pruebas y su generador antes de D-677).
- **Las contraseñas siguen viajando del navegador al servidor** al presionar Registrar y Aceptar, como en cualquier formulario: eso lo protege HTTPS en la instalación.
