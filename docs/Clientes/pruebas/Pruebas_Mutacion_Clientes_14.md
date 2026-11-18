# Pruebas — Mutación 14 — Clientes

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La verificación del análisis de caja blanca de clientes (D-921): cada decisión de las tres operaciones analizadas que es un `if` o un `except` del código de clientes, y los dos casos nuevos (CP-1650 y CP-1651) |
| **Pruebas** | Para cada mutante, solo los casos citados para esa decisión en la sección 6 de [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_13.md](Pruebas_Mutacion_Clientes_13.md) |
| **Método** | 57 mutantes, en una copia del proyecto: la condición negada, el `except` que no atrapa nada o el control salteado. Cada uno se aplica, se corren esos casos y se restaura. Un camino cuenta como verificado si alguno de sus casos falla. |
| **Cambios en el proyecto** | Ninguno en el código (respuestas 263 a 265 del autor). |

---

## 1. Resultado

**Las 54 decisiones, detectadas; de los 3 mutantes de los casos nuevos, 2 detectados y 1 equivalente.**

### 1. La reserva desde el enlace

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 1.1 el enlace existe y se envió | `models.py`:302, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/un-codigo-que-no-existe/` |
| 1.2 el cliente está dado de baja | `models.py`:306, condición negada | Detectado | `test_un_enlace_que_no_es_valido` |
| 1.3 el enlace ya se usó | `models.py`:308, condición negada | Detectado | `test_un_enlace_ya_utilizado` |
| 1.4 el enlace fue reemplazado | `models.py`:315, condición negada | Detectado | `test_el_orden_de_los_controles_del_enlace_reemplazado` |
| 1.5 el enlace venció | `models.py`:320, condición negada | Detectado | `test_un_enlace_vencido` |
| 1.6 el descuento se aplica | `models.py`:455, condición negada | Detectado | `test_la_promocion_ya_no_esta_disponible` |
| 1.7 plazo o expiración | `models.py`:458, condición negada | Detectado | `test_reserva_de_un_descuento_por_expiracion_separada_por_lote` |
| 1.8 el producto tiene precio y disponible | `models.py`:474, condición negada | Detectado | `test_la_promocion_ya_no_esta_disponible` |
| 1.9 queda algún producto | `models.py`:330, condición negada | Detectado | `test_la_promocion_ya_no_esta_disponible` |
| 1.10 abrir rechaza (página) | `views/clientes.py`:719, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/codigo-de-prueba-del-enlace-de-verano/` |
| 1.10 abrir rechaza (Realizar reserva) | `views/clientes.py`:734, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/codigo-de-prueba-del-enlace-de-verano/confirmar/` |
| 1.10 abrir rechaza (Aceptar) | `views/clientes.py`:783, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/codigo-de-prueba-del-enlace-de-verano/aplicar/` |
| 1.10 abrir rechaza (Cancelar) | `views/clientes.py`:850, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/codigo-de-prueba-del-enlace-de-verano/cancelar/` |
| 1.11 producto alterado | `forms.py`:190, condición negada | Detectado | `ERROR    apps.clientes.views.clientes:clientes.py:807 No se pudo registrar la reserva del enlace.` |
| 1.11 ningún producto marcado | `forms.py`:193, condición negada | Detectado | `test_aceptar_con_datos_alterados` |
| 1.11 cantidad vacía | `forms.py`:144, condición negada | Detectado | `test_cantidad_vacia_en_cero_o_negativa[vacia]` |
| 1.11 cantidad que no es un número | `forms.py`:149, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/codigo-de-prueba-del-enlace-de-verano/aplicar/` |
| 1.11 cantidad no finita | `forms.py`:151, condición negada | Detectado | `test_aceptar_con_datos_alterados` |
| 1.11 cantidad mayor a 0 | `forms.py`:154, condición negada | Detectado | `test_cantidad_vacia_en_cero_o_negativa[cero]` |
| 1.11 cantidad entera | `forms.py`:160, condición negada | Detectado | `test_cantidades_enteras_y_con_decimales` |
| 1.11 hasta dos decimales | `forms.py`:163, condición negada | Detectado | `test_cantidades_enteras_y_con_decimales` |
| 1.11 no supera lo disponible | `forms.py`:166, condición negada | Detectado | `test_mas_de_lo_disponible` |
| 1.11 precio mostrado finito | `forms.py`:182, condición negada | Detectado | CP-922 (citado al principio solo con CP-927) |
| 1.11 lo mostrado es lo actual | `forms.py`:184, condición negada | Detectado | `test_los_datos_de_la_promocion_cambiaron` |
| 1.11 los datos cambiaron | `forms.py`:208, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/codigo-de-prueba-del-enlace-de-verano/confirmar/` |
| 1.12 Realizar reserva: formulario | `views/clientes.py`:738, condición negada | Detectado | `test_cantidad_vacia_en_cero_o_negativa[vacia]` |
| 1.13 Aceptar: formulario | `views/clientes.py`:787, condición negada | Detectado | `test_al_aceptar_algo_cambio` |
| 1.14 registrar: sin productos | `models.py`:363, condición negada | Detectado | `test_el_alta_rechaza_lo_que_ya_no_es_actual[precio]` |
| 1.14 registrar: faltan unidades | `models.py`:384, condición negada | Detectado | `test_el_alta_rechaza_lo_que_ya_no_es_actual[no_alcanza]` |
| 1.15 en lotes o no | `models.py`:504, condición negada | Detectado | `test_reserva_de_un_descuento_por_expiracion_separada_por_lote` |
| 1.15 reparto en lotes | `models.py`:509, condición negada | Detectado | `test_reserva_de_un_descuento_por_expiracion_separada_por_lote` |
| 1.16 rechazo del registro | `views/clientes.py`:794, el except no atrapa | Detectado | `ERROR    apps.clientes.views.clientes:clientes.py:807 No se pudo registrar la reserva del enlace.` |
| 1.16 rechazo por el enlace | `views/clientes.py`:795, condición negada | Detectado | `test_algo_cambia_justo_antes_de_registrar` |
| 1.18 falla inesperada | `views/clientes.py`:806, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/reservar/codigo-de-prueba-del-enlace-de-verano/aplicar/` |
| 1.19 aviso general | `views/clientes.py`:693, condición negada | Detectado | `ERROR    apps.clientes.views.clientes:clientes.py:807 No se pudo registrar la reserva del enlace.` |

### 2. El envío de la promoción

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 2.2 el descuento se aplica | `tasks.py`:167, condición negada | Detectado | `test_un_descuento_que_ya_no_se_aplica_no_se_notifica` |
| 2.3 sin clientes activos | `tasks.py`:172, condición negada | Detectado | `test_sin_clientes_activos_no_se_envia_nada` |
| 2.4 plazo o expiración | `tasks.py`:175, condición negada | Detectado | `test_correo_de_un_descuento_por_expiracion` |
| 2.5 falla el correo a un cliente | `tasks.py`:200, el except no atrapa | Detectado | `test_falla_del_correo_al_gerente[falla_el_correo_al_gerente]` |
| 2.6 hubo clientes sin notificar | `tasks.py`:207, condición negada | Detectado | `ERROR    apps.clientes.tasks:tasks.py:201 No se pudo enviar la promoción a laura.fernandez@correo.com.` |
| 2.7 hay un gerente activo | `tasks.py`:125, condición negada | Detectado | CP-905 (citado al principio solo con CP-906) |
| 2.8 falla el correo al gerente | `tasks.py`:138, el except no atrapa | Detectado | `ERROR    apps.clientes.tasks:tasks.py:201 No se pudo enviar la promoción a laura.fernandez@correo.com.` |
| 2.9 el plazo cruza el año | `tasks.py`:69, condición negada | Detectado | `test_fecha_limite_de_un_plazo_que_cruza_el_fin_de_anio[fecha0]` |
| 2.10 producto por peso | `tasks.py`:106, condición negada | Detectado | `test_datos_de_un_producto_por_peso_y_de_un_lote` |

### 3. El alta de un cliente

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 3.1 permiso (Aceptar) | `views/clientes.py`:207, condición negada | Detectado | `test_sin_el_permiso_se_informa_que_no_tiene_acceso` |
| 3.1 permiso (Confirmar) | `views/clientes.py`:259, condición negada | Detectado | `test_sin_el_permiso_se_informa_que_no_tiene_acceso` |
| 3.2 Aceptar: formulario | `views/clientes.py`:211, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/agregar/confirmar/` |
| 3.3 Confirmar: formulario | `views/clientes.py`:263, condición negada | Detectado | `test_al_confirmar_los_datos_ya_no_son_validos` |
| 3.4 Cancelar: formulario | `views/clientes.py`:243, condición negada | Detectado | `test_cancelar_de_la_confirmacion_valida_los_datos` |
| 3.5 datos válidos (modelo) | `models.py`:137, control salteado | Detectado | `test_dato_obligatorio[nombre]` |
| 3.6 DNI repetido | `models.py`:114, condición negada | Detectado | `test_dni_repetido[30123456-Ya existe un cliente con ese DNI: "P\xe9rez, Juan".]` |
| 3.7 la base rechaza el DNI | `models.py`:141, el except no atrapa | Detectado | `test_dos_altas_con_el_mismo_dni` |
| 3.9 falla inesperada | `views/clientes.py`:283, el except no atrapa | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Alta de cliente (Carlos Benítez).` |
| 3.10 falla el correo | `views/clientes.py`:164, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /clientes/agregar/aplicar/` |

### Los casos nuevos

| Mutante | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| N1 el rechazo del modelo en la vista del alta | `views/clientes.py`:280, el except no atrapa | Detectado | CP-1650 |
| N2 los errores del modelo con su dato | `forms.py`:84, condición negada | Sobrevive: **equivalente** | — |
| N3 el enlace que deja de valer después del rechazo | `views/clientes.py`:801, el except no atrapa | Detectado | CP-1651 |

## 2. Observaciones

- **1.11 y 2.7** sobrevivieron en la primera corrida porque el caso estaba mal citado; con el caso que verifica la otra salida de la decisión, se detectan. En 1.11, el lado del precio &quot;NaN&quot; no se distingue: la comparación siguiente ya lo rechaza (el control es redundante y queda como protección, respuesta 265).
- **N2 es equivalente.** En el alta, el modelo informa siempre errores de un dato; para esos, poner el error sin campo o en su campo da lo mismo, porque Django lo reparte en sus datos. La otra rama (un error general) solo la usa la modificación, que no se analiza (respuesta 263).
- No hubo que cambiar ninguna prueba.
