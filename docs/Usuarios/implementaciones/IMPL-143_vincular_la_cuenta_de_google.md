# IMPL-143: Vincular la cuenta de Google

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Usuarios |
| **Tipo de cambio** | Caso de uso nuevo del TF del 13/11/2026 (CU-129), con TDD |
| **Aprobado por** | Autor del proyecto: la misma dirección de vuelta de Google con la acción &quot;vincular&quot;; la página &quot;Vincular cuenta de Google&quot;; aceptar un correo de Google distinto del de la cuenta si no es de otra cuenta; los mensajes de los rechazos; el enlace o &quot;Cuenta de Google vinculada&quot; en Mi cuenta; el anuncio y el mensaje de éxito; sin desvinculación; los nombres (`vincular_google`, `validar_vincular_google`, `vincular_con_google`, `vuelta_para_vincular`, `vincular_google`, `aplicar_vincular_google`, `cancelar_vincular_google`, `vincular_google.html`, el dato `google_vincular` de la sesión, `test_vincular_google.py` y las ayudas de las pruebas); los estilos nuevos; el aviso de falla inesperada con CP-1375; el cierre de la mutación (CP-1368, paso 3) |
| **Decisiones** | D-753 (modelo de usuarios), D-754 a D-756 (pantallas de usuarios) |
| **Registros** | [Fase roja 14](../pruebas/Pruebas_FRoja_Usuarios_14.md), [fase verde 20](../pruebas/Pruebas_FVerde_Usuarios_20.md), [mutación 23](../pruebas/Pruebas_Mutacion_Usuarios_23.md) |

---

## 1. Qué se resolvió

- **Vincular la cuenta de Google desde Mi cuenta:** si la cuenta no está vinculada, &quot;Vincular cuenta de Google&quot; lleva a Google; a la vuelta, una página pregunta si se quiere vincular la cuenta de Google elegida (mostrando su correo), con Aceptar y Cancelar. Aceptar la vincula: desde entonces la cuenta entra con su contraseña o con Google. Si ya está vinculada, Mi cuenta dice &quot;Cuenta de Google vinculada&quot;.
- **El correo de Google** puede ser distinto del de la cuenta, siempre que no sea el de otra cuenta; el correo de la cuenta no cambia.
- **Los rechazos:** la cuenta ya vinculada, la cuenta de Google de otra cuenta, el correo de otra cuenta, Google no autentica (vuelta inválida, la persona canceló o el correo no está verificado), Google no responde, y una falla inesperada al aceptar. Se informan en la primera pantalla del usuario.
- **Google Cloud Console:** no hace falta registrar nada nuevo: la vinculación vuelve por la misma dirección que el ingreso con Google (`/google/vuelta/`). Al desplegar, igual que para el ingreso, hay que agregar esa dirección con el dominio del servidor.
- **No hay desvinculación** (decisión del autor).

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/usuarios/models.py` | `validar_vincular_google(id_google, correo)` (los controles, sin guardar) y `vincular_google(id_google, correo)` (con el usuario bloqueado y releído). |
| `apps/usuarios/views/google.py` | `vincular_con_google` (la ida), `vuelta_para_vincular` (la vuelta cuando la acción es &quot;vincular&quot;; `vuelta_de_google` la deriva), `vincular_google` (la página), `aplicar_vincular_google` y `cancelar_vincular_google`. |
| `apps/usuarios/urls.py` | Las cuatro direcciones, bajo `google/vincular/`. |
| `apps/usuarios/templates/usuarios/vincular_google.html` (nuevo) | La página de la vinculación, con el estilo de la del registro con Google. |
| `apps/usuarios/templates/usuarios/partials/_modal_mi_cuenta.html` | El enlace a Google o &quot;Cuenta de Google vinculada&quot;. |
| `static/css/modales.css` | `a.mi-cuenta-google` (sin subrayado) y `.mi-cuenta-google.vinculada` (en dorado, sin acción). |
| `static/css/registro.css` | `.vincular-pregunta` y el ancho de los formularios de Aceptar y Cancelar. |
| Pruebas | La sección 13 de `test_models.py`, `test_vincular_google.py` (nuevo) y CP-1265 en `test_mi_cuenta.py`. |
| Documentos | D-753 a D-756, los casos CP-1362 a CP-1375 y el cambio de CP-1265. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2798 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. Este paso no tiene migración: la base real no se tocó. |
| Mutación | 22 de 22 (ver la mutación 23). |
| Verificación manual | A cargo del autor (recargando con Ctrl+F5): en Mi cuenta, &quot;Vincular cuenta de Google&quot; lleva a Google; al volver, la página pregunta con el correo elegido; Aceptar vincula y Mi cuenta pasa a decir &quot;Cuenta de Google vinculada&quot;; después se puede entrar con el botón de Google del inicio de sesión. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_google_codigo` (código) y `scratchpad/respaldo_google_docs` (documentos).
- **Cambios del autor en el medio:** las correcciones de los comentarios de `apps/inventario/models.py` se copiaron a las copias de prueba antes de correr.
