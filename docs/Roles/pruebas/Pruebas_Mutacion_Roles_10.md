# Pruebas — Mutación 10 — Roles

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La verificación del análisis de caja blanca de roles (D-927): cada decisión de las tres operaciones analizadas que es un `if`, un `except` o una parte de una condición del código de roles, y los caminos de los casos nuevos (CP-1657 a CP-1659) |
| **Pruebas** | Para cada mutante, solo los casos citados para esa decisión en la sección 6 de [PRUEBAS_roles_modelos.md](PRUEBAS_roles_modelos.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Roles_9.md](Pruebas_Mutacion_Roles_9.md) |
| **Método** | 49 mutantes, en una copia del proyecto: la condición negada o el `except` que no atrapa nada. Cada uno se aplica, se corren esos casos y se restaura. Un camino cuenta como verificado si alguno de sus casos falla. |
| **Cambios en el proyecto** | Ninguno en el código (respuestas 286 a 289 del autor). |

---

## 1. Resultado

**De los 45 mutantes de las decisiones, 44 detectados y 1 equivalente. Los 4 mutantes de los caminos nuevos, detectados por los casos nuevos.**

### 1. El alta de un rol

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 1.1 es el gerente (ventana) | `views/roles.py`:139, condición negada | Detectado | `test_solo_el_gerente` |
| 1.1 es el gerente (Aceptar) | `views/roles.py`:152, condición negada | Detectado | `test_solo_el_gerente` |
| 1.1 es el gerente (Cancelar) | `views/roles.py`:183, condición negada | Detectado | `test_solo_el_gerente` |
| 1.1 es el gerente (Confirmar) | `views/roles.py`:201, condición negada | Detectado | `test_solo_el_gerente` |
| 1.2 Aceptar: formulario válido | `views/roles.py`:156, condición negada | Detectado | `test_con_datos_validos_pide_la_confirmacion` |
| 1.3 los datos no cumplen las reglas | `models.py`:126, el except no atrapa | Detectado | `test_varios_errores_a_la_vez` |
| 1.4 nombre repetido entre activos | `models.py`:106, el except no atrapa | Detectado | `test_nombre_repetido[cajero]` |
| 1.5 la baja cuenta aunque no se edite | `models.py`:102, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /admin/roles/rol/3/change/` |
| 1.6 sin permisos | `models.py`:128, condición negada | Detectado | `test_el_rol_debe_tener_al_menos_un_permiso` |
| 1.7 hay errores | `models.py`:130, condición negada | Detectado | `test_alta_con_datos_validos` |
| 1.8 la base rechaza el nombre | `models.py`:136, el except no atrapa | Detectado | `test_dos_altas_con_el_mismo_nombre` |
| 1.9 Confirmar: siguen siendo válidos | `views/roles.py`:205, condición negada | Detectado | `test_aceptar_registra_el_rol` |
| 1.11 falla inesperada | `views/roles.py`:225, el except no atrapa | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Alta de rol (Supervisor).` |

### 2. La modificación de un rol

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 2.1 es el gerente | `views/roles.py`:246, condición negada | Detectado | `test_solo_el_gerente` |
| 2.2 el rol no existe | `views/roles.py`:249, condición negada | Detectado | `test_los_roles_que_no_se_modifican[gerente-El rol de gerente no se puede modificar.]` |
| 2.3 es el rol de gerente (vista) | `views/roles.py`:251, condición negada | Detectado | `test_los_roles_que_no_se_modifican[gerente-El rol de gerente no se puede modificar.]` |
| 2.4 dado de baja (vista) | `views/roles.py`:253, condición negada | Detectado | `test_aceptar_vuelve_a_controlar` |
| 2.1-4 aviso (ventana) | `views/roles.py`:269, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /roles/3/editar/` |
| 2.1-4 aviso (Aceptar) | `views/roles.py`:283, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /roles/3/editar/confirmar/` |
| 2.1-4 aviso (Cancelar) | `views/roles.py`:312, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /roles/3/editar/volver/` |
| 2.1-4 aviso (Confirmar) | `views/roles.py`:334, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /roles/3/editar/aplicar/` |
| 2.5 Aceptar: formulario válido | `views/roles.py`:288, condición negada | Detectado | `test_aceptar_pide_la_confirmacion` |
| 2.6 Confirmar: siguen siendo válidos | `views/roles.py`:338, condición negada | Detectado | `test_aceptar_modifica_el_rol` |
| 2.7 es el rol de gerente (modelo) | `models.py`:158, condición negada | Detectado | `test_no_se_modifica_el_rol_de_gerente` |
| 2.8 dado de baja (modelo) | `models.py`:160, condición negada | Detectado | `test_no_se_modifica_un_rol_dado_de_baja` |
| 2.9 datos inválidos | `models.py`:167, el except no atrapa | Detectado | `test_modificar_sin_permisos` (CP-1205; citado al principio solo con CP-1047 y CP-1048) |
| 2.10 sin permisos | `models.py`:169, condición negada | Detectado | `test_modificar_sin_permisos` |
| 2.11 hay errores | `models.py`:171, condición negada | Detectado | `test_modificar_sin_permisos` |
| 2.12 la base rechaza el nombre | `models.py`:177, el except no atrapa | Detectado | `test_dos_modificaciones_al_mismo_nombre` |
| 2.13 el rechazo relee el rol | `models.py`:180, el except no atrapa | Sobrevive: **equivalente** | — |
| 2.16 falla inesperada | `views/roles.py`:362, el except no atrapa | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Modificación de rol (Vendedor).` |

### 3. La baja de un rol

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 3.1 es el gerente | `views/roles.py`:436, condición negada | Detectado | `test_solo_el_gerente` |
| 3.2 el rol no existe | `views/roles.py`:439, condición negada | Detectado | `test_los_roles_que_no_se_dan_de_baja[gerente-El rol de gerente no se puede dar de baja.]` |
| 3.3 es el rol de gerente (vista) | `views/roles.py`:441, condición negada | Detectado | `test_los_roles_que_no_se_dan_de_baja[gerente-El rol de gerente no se puede dar de baja.]` |
| 3.4 es el rol Empleado (vista) | `views/roles.py`:443, condición negada | Detectado | `test_los_roles_que_no_se_dan_de_baja[empleado-El rol de empleado no se puede dar de baja.]` |
| 3.5 dado de baja (vista) | `views/roles.py`:445, condición negada | Detectado | `test_aceptar_vuelve_a_controlar` |
| 3.1-5 aviso (confirmación) | `views/roles.py`:459, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /roles/3/baja/` |
| 3.1-5 aviso (Aceptar) | `views/roles.py`:505, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /roles/3/baja/aplicar/` |
| 3.6 el usuario queda sin roles | `views/roles.py`:472, condición negada | Detectado | `test_la_confirmacion_de_la_baja` |
| 3.7 ningún usuario tiene el rol | `views/roles.py`:483, esa parte de la condición negada | Detectado | `test_la_confirmacion_de_la_baja` |
| 3.8 es el rol de gerente (modelo) | `models.py`:199, condición negada | Detectado | `test_dar_de_baja_desde_el_admin` |
| 3.9 es el rol Empleado (modelo) | `models.py`:201, condición negada | Detectado | `test_dar_de_baja_desde_el_admin` |
| 3.10 ya dado de baja (modelo) | `models.py`:203, condición negada | Detectado | `test_dar_de_baja_un_rol_ya_dado_de_baja` |
| 3.11 la falla deshace la baja | `models.py`:208, el except no atrapa | Detectado | `test_la_baja_se_deshace_si_falla_la_revocacion` |
| 3.13 falla inesperada | `views/roles.py`:512, el except no atrapa | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Baja de rol (Cajero).` |

### Los caminos nuevos

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 1.10 el alta rechaza después del formulario | `views/roles.py`:219, el except no atrapa | Detectado | `test_al_registrar_otro_registro_el_mismo_nombre` |
| 2.14 la modificación rechaza después del formulario | `views/roles.py`:352, el except no atrapa | Detectado | `test_al_modificar_algo_cambio[otro_tomo_el_nombre]` |
| 2.15 por el estado del rol o por los datos | `views/roles.py`:357, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /roles/3/editar/aplicar/` |
| 3.12 la baja se rechaza después del control | `views/roles.py`:510, el except no atrapa | Detectado | `test_al_dar_de_baja_otro_ya_lo_habia_dado_de_baja` |

## 2. Observaciones

- **2.9** sobrevivió en la primera corrida porque el caso estaba mal citado (solo CP-1047 y CP-1048); con CP-1205, que pide informar la falta de permisos junto con los demás errores, se detecta.
- **2.13 es equivalente.** Si el rol rechazado no se vuelve a leer en memoria, nada cambia: la vista y el admin vuelven a leer el rol de la base, y lo documentado (con datos inválidos no cambia nada, D-622) se cumple igual. Se corrió con los 16 casos de la modificación y ninguno falla (respuesta 288).
- No hubo que cambiar ninguna prueba existente.
