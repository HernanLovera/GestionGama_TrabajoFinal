# Pruebas — Mutación 24 — Usuarios

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La verificación del análisis de caja blanca de usuarios (D-924): cada decisión de las tres operaciones analizadas que es un `if`, un `except` o una parte de una condición del código de usuarios, y los caminos de los casos nuevos (CP-1652 a CP-1656) |
| **Pruebas** | Para cada mutante, solo los casos citados para esa decisión en la sección 6 de [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_23.md](Pruebas_Mutacion_Usuarios_23.md) |
| **Método** | 89 mutantes, en una copia del proyecto: la condición negada, el `except` que no atrapa nada o una parte de la condición anulada. Cada uno se aplica, se corren esos casos y se restaura. Un camino cuenta como verificado si alguno de sus casos falla. |
| **Cambios en el proyecto** | Ninguno en el código (respuestas 273 a 278 del autor). |

---

## 1. Resultado

**De los 83 mutantes de las decisiones, 81 detectados, 1 equivalente y 1 de un control redundante. Los 6 mutantes de los caminos nuevos, detectados por los casos nuevos.**

### 1. El registro

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 1.1 sesión iniciada (pantalla) | `views/registro.py`:33, condición negada | Detectado | `test_con_la_sesion_iniciada` |
| 1.1 sesión iniciada (Registrar) | `views/registro.py`:53, condición negada | Detectado | `test_con_la_sesion_iniciada` |
| 1.1 sesión iniciada (Aceptar) | `views/registro.py`:91, condición negada | Detectado | `test_con_la_sesion_iniciada` |
| 1.2 la contraseña repetida no coincide | `forms.py`:181, condición negada | Detectado | `test_aceptar_vuelve_a_controlar_los_datos` |
| 1.3 los datos no cumplen las reglas | `models.py`:203, el except no atrapa | Detectado | `test_datos_obligatorios` |
| 1.4 DNI y teléfono: error de formato (except) | `models.py`:175, el except no atrapa | Detectado | `test_el_dni_y_el_telefono_demasiado_largos` |
| 1.4 DNI y teléfono: error de formato | `models.py`:179, condición negada | Detectado | `test_el_dni_y_el_telefono_demasiado_largos` |
| 1.5 falta la contraseña | `models.py`:207, condición negada | Detectado | `test_datos_con_solo_espacios[nombre]` |
| 1.6 menos de 8 caracteres | `models.py`:211, condición negada | Detectado | `test_mayusculas_y_caracteres_especiales` |
| 1.7 sin mayúscula | `models.py`:213, condición negada | Detectado | `test_mayusculas_y_caracteres_especiales` |
| 1.8 sin número | `models.py`:215, condición negada | Detectado | `test_mayusculas_y_caracteres_especiales` |
| 1.9 sin carácter especial | `models.py`:217, condición negada | Detectado | `test_mayusculas_y_caracteres_especiales` |
| 1.10 un control de Django falla | `models.py`:237, el except no atrapa | Detectado | `test_controles_de_django[comun]` |
| 1.10 hay requisitos sin cumplir | `models.py`:239, condición negada | Detectado | `test_controles_de_django[comun]` |
| 1.11 hay errores (usuario) | `models.py`:241, condición negada | Detectado | `test_datos_con_solo_espacios[nombre]` |
| 1.12 registro sin confirmar con el DNI | `models.py`:533, condición negada | Detectado | `test_los_controles_en_orden` |
| 1.13 registro sin confirmar con el correo | `models.py`:535, condición negada | Detectado | `test_los_controles_en_orden` |
| 1.12-13 hay errores (registro) | `models.py`:539, condición negada | Detectado | `test_los_controles_en_orden` |
| 1.14 el usuario rechaza (except) | `models.py`:556, el except no atrapa | Detectado | `test_los_controles_en_orden` |
| 1.14 el registro rechaza (except) | `models.py`:570, el except no atrapa | Detectado | `test_los_controles_en_orden` |
| 1.14 el dato ya tenía un error | `models.py`:573, condición negada | Detectado | `test_los_controles_en_orden` |
| 1.15 hay errores (validar) | `models.py`:575, condición negada | Detectado | `test_datos_con_solo_espacios[nombre]` |
| 1.16 Registrar: datos válidos | `views/registro.py`:57, condición negada | Detectado | `test_con_datos_validos_abre_la_confirmacion` |
| 1.17 la copia sin las contraseñas | `views/registro.py`:71, esa parte de la condición anulada | Detectado | `test_la_contrasena_no_vuelve_en_la_confirmacion` |
| 1.18 Aceptar: siguen siendo válidos | `views/registro.py`:95, condición negada | Detectado | `test_aceptar_guarda_el_registro_y_envia_el_correo` |
| 1.19 la base rechaza el guardado | `models.py`:599, el except no atrapa | Detectado | `test_dos_registros_con_el_mismo_dato[dni]` |
| 1.21 el correo de confirmación falla | `views/registro.py`:126, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /registro/aplicar/` |
| 1.22 el código no es válido | `models.py`:624, el except no atrapa | Detectado | `test_confirmar_el_registro` |
| 1.23 el registro no está sin confirmar | `models.py`:630, condición negada | Detectado | `test_registro_con_datos_validos` |
| 1.24 dentro de su hora | `models.py`:632, condición negada | Detectado | `test_registro_con_datos_validos` |
| 1.25 no se dio de alta | `models.py`:654, condición negada | Detectado | `test_registro_con_datos_validos` |
| 1.26 la página del enlace rechaza | `views/registro.py`:155, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /registro/correo/AQ:1xRUPI:Sdi5poGI_FGC4wpOEX92eWurlhdYaiVxC95AZw9OTWs/` |
| 1.27 el correo al gerente falla | `tasks.py`:83, el except no atrapa | Sobrevive: **equivalente** | — |

### 2. El registro con Google (con la vuelta de Google entera)

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 2.1 sesión iniciada (ir a Google) | `views/google.py`:40, condición negada | Detectado | `test_la_ida_a_google[usuarios:iniciar_sesion_con_google]` |
| 2.1 sesión iniciada (registrarse) | `views/google.py`:51, condición negada | Detectado | `test_sin_los_datos_de_google_cancelar_y_con_la_sesion_iniciada` |
| 2.1 sesión iniciada (vuelta) | `views/google.py`:71, condición negada | Detectado | `test_sin_los_datos_de_google_cancelar_y_con_la_sesion_iniciada` |
| 2.1 sesión iniciada (pantalla) | `views/google.py`:137, condición negada | Detectado | `test_sin_los_datos_de_google_cancelar_y_con_la_sesion_iniciada` |
| 2.1 sesión iniciada (Registrar) | `views/google.py`:158, condición negada | Detectado | `test_sin_los_datos_de_google_cancelar_y_con_la_sesion_iniciada` |
| 2.1 sesión iniciada (Aceptar) | `views/google.py`:190, condición negada | Detectado | `test_sin_los_datos_de_google_cancelar_y_con_la_sesion_iniciada` |
| 2.1 sesión iniciada (Cancelar) | `views/google.py`:245, condición negada | Detectado | `test_sin_los_datos_de_google_cancelar_y_con_la_sesion_iniciada` |
| 2.2 la vuelta es para vincular | `views/google.py`:69, condición negada | Detectado | `test_iniciar_sesion_con_google` |
| 2.3 Google avisa un error | `forms.py`:224, esa parte de la condición anulada | Detectado | `test_los_errores_de_la_vuelta` |
| 2.4 falta el código | `forms.py`:225, esa parte de la condición anulada | Detectado | `test_los_errores_de_la_vuelta` |
| 2.5 no hay código guardado | `forms.py`:226, esa parte de la condición anulada | Sobrevive: **redundante** | — |
| 2.6 el código no coincide | `forms.py`:227, esa parte de la condición anulada | Detectado | `test_los_errores_de_la_vuelta` |
| 2.3-6 la vuelta no es válida | `views/google.py`:76, condición negada | Detectado | `test_los_errores_de_la_vuelta` |
| 2.7 Google no responde | `views/google.py`:81, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /google/vuelta/` |
| 2.8 correo no verificado | `views/google.py`:84, condición negada | Detectado | `test_los_errores_de_la_vuelta` |
| 2.9 la acción es iniciar sesión | `views/google.py`:89, condición negada | Detectado | `test_iniciar_sesion_con_google` |
| 2.10 ninguna cuenta vinculada | `views/google.py`:90, condición negada | Detectado | `test_iniciar_sesion_con_google` |
| 2.11 la cuenta está pendiente | `views/google.py`:95, condición negada | Detectado | `test_iniciar_sesion_con_google` |
| 2.12 la cuenta no está activa | `views/google.py`:97, condición negada | Detectado | `test_iniciar_sesion_con_google` |
| 2.13 la cuenta de Google ya registrada (vuelta) | `views/google.py`:114, condición negada | Detectado | `test_la_vuelta_del_registro` |
| 2.14 el correo ya tiene cuenta (vuelta) | `views/google.py`:119, condición negada | Detectado | `test_la_vuelta_del_registro` |
| 2.15 sin los datos de Google (pantalla) | `views/google.py`:140, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /google/registro/` |
| 2.15 sin los datos de Google (Registrar) | `views/google.py`:161, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /google/registro/confirmar/` |
| 2.15 sin los datos de Google (Aceptar) | `views/google.py`:193, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /google/registro/aplicar/` |
| 2.16 Registrar: datos válidos | `views/google.py`:164, condición negada | Detectado | `test_registrar` |
| 2.16 el formulario recibe el rechazo | `forms.py`:264, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /google/registro/confirmar/` |
| 2.17 los datos no cumplen las reglas | `models.py`:267, el except no atrapa | Detectado | `test_registrar` |
| 2.18 el error del correo es de cuenta existente | `models.py`:273, esa parte de la condición anulada | Detectado | `test_el_correo_de_una_cuenta_existente` |
| 2.19 el DNI ya tenía un error | `models.py`:278, condición negada | Detectado | `test_registrar` |
| 2.20 registro sin confirmar con el DNI | `models.py`:283, el except no atrapa | Detectado | `test_registrar` |
| 2.20 hay errores | `models.py`:285, condición negada | Detectado | `test_registrar` |
| 2.21 la cuenta de Google ya registrada (modelo) | `models.py`:299, condición negada | Detectado | `test_el_correo_de_una_cuenta_existente` |
| 2.24 Aceptar: siguen siendo válidos | `views/google.py`:196, condición negada | Detectado | `test_aceptar_da_de_alta_la_cuenta_y_avisa_al_gerente` |

### 3. El inicio de sesión

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 3.1 sesión iniciada | `views/sesion.py`:49, condición negada | Detectado | `test_con_la_sesion_iniciada_el_inicio_lleva_a_su_pantalla` |
| 3.2 detrás de un proxy | `views/sesion.py`:35, condición negada | Detectado | `test_detras_de_nginx_los_intentos_se_cuentan_por_dispositivo_real` |
| 3.3 es POST | `views/sesion.py`:55, condición negada | Detectado | `test_credenciales_invalidas[otro@gama.com-Ferre#2026]` |
| 3.4 el dispositivo está bloqueado | `forms.py`:53, condición negada | Detectado | `test_cinco_intentos_fallidos_bloquean_el_dispositivo` |
| 3.5 falta el correo o la contraseña | `forms.py`:61, condición negada | Detectado | `test_lo_que_no_cuenta_como_intento_fallido` |
| 3.6 la cuenta no existe | `forms.py`:66, esa parte de la condición anulada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /login/` |
| 3.7 la contraseña es incorrecta | `forms.py`:66, esa parte de la condición anulada | Detectado | `test_credenciales_invalidas[juan@gama.com-Otra#2026]` |
| 3.8 es el quinto fallo | `forms.py`:68, condición negada | Detectado | `test_cinco_intentos_fallidos_bloquean_el_dispositivo` |
| 3.9 la cuenta está pendiente | `forms.py`:90, condición negada | Detectado | `test_una_cuenta_dada_de_baja` |
| 3.10 la cuenta no está activa | `forms.py`:94, condición negada | Detectado | `test_se_cierra_la_sesion_del_usuario` |
| 3.11 el formulario es válido | `views/sesion.py`:57, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /login/` |
| 3.12 las marcas son válidas | `views/sesion.py`:76, condición negada | Detectado | `test_los_avisos_de_la_direccion[vencida]` |
| 3.13 la sesión venció | `views/sesion.py`:79, condición negada | Detectado | `test_los_avisos_de_la_direccion[vencida]` |
| 3.14 el registro quedó pendiente | `views/sesion.py`:82, condición negada | Detectado | `test_aceptar_da_de_alta_la_cuenta_y_avisa_al_gerente` |
| 3.13 el valor exacto de sesion_vencida | `forms.py`:120, esa parte de la condición anulada | Detectado | `test_los_avisos_de_la_direccion[vencida]` |
| 3.14 el valor exacto de registro | `forms.py`:123, esa parte de la condición anulada | Detectado | `test_los_avisos_de_la_direccion[vencida]` |
| 3.15 tiene el permiso de la pantalla | `servicios.py`:66, condición negada | Detectado | `test_la_primera_pantalla_que_puede_ver[gerente]` |

### Los caminos nuevos

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 1.20 Aceptar: el registro rechaza después del formulario | `views/registro.py`:121, el except no atrapa | Detectado | `test_al_guardar_otra_persona_registro_el_mismo_dni` |
| 1.25 ya existe una cuenta con su DNI o correo | `models.py`:650, esa parte de la condición anulada | Detectado | `test_la_cuenta_se_creo_por_otro_medio[dni]` |
| 2.22 la base rechaza el alta | `models.py`:315, el except no atrapa | Detectado | `test_dos_registros_con_google_a_la_vez[cuenta_de_google]` |
| 2.23 por la cuenta de Google | `models.py`:318, condición negada | Detectado | `test_dos_registros_con_google_a_la_vez[cuenta_de_google]` |
| 2.24 Aceptar: los datos ya no valen | `views/google.py`:196, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /google/registro/aplicar/` |
| 2.25 Aceptar: el registro rechaza después del formulario | `views/google.py`:208, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /google/registro/aplicar/` |

## 2. Observaciones

- **1.27 es equivalente.** Si el error del correo al gerente no se atrapa, la tarea termina con error, pero lo documentado se cumple igual (D-600): el registro queda hecho y la notificación llega. CP-1171 no lo distingue, y no hay nada documentado que lo haga.
- **2.5 es un control redundante.** El código de la ida que llega en la vuelta es siempre un texto (vacío si no llega); sin código guardado en la sesión, la comparación de la decisión 6 ya rechaza la vuelta. El paso que se había propuesto para CP-1297 no lo distinguía y se quitó (respuesta 278); el control queda como protección.
- Los mutantes de los caminos nuevos se corrieron con los casos nuevos. El de 2.5 también se repitió con el paso propuesto para CP-1297, y sobrevivió igual.
- No hubo que cambiar ninguna prueba existente.
