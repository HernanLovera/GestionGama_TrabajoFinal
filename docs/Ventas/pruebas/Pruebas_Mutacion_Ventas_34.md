# Pruebas — Mutación 34 — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Alcance** | La verificación del análisis de caja blanca de ventas (D-918): cada decisión de las cinco operaciones analizadas que es un `if` o un `except` del código de ventas |
| **Pruebas** | Para cada mutante, solo los casos citados para esa decisión en la sección 6 de [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_33.md](Pruebas_Mutacion_Ventas_33.md) |
| **Método** | 93 mutantes, en una copia del proyecto: la condición negada, el `except` que no atrapa nada o el control salteado. Cada uno se aplica, se corren esos casos y se restaura. Un camino cuenta como verificado si alguno de sus casos falla. |
| **Cambios en el proyecto** | Ninguno en el código (respuestas 253 y 255 del autor). |

---

## 1. Resultado

**93 de 93 detectados.** Todos los caminos del análisis están verificados por sus casos, no solo recorridos de paso.

### 1. Registrar una venta en efectivo

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 1.1 permiso | `views/registro.py`:179, condición negada | Detectado | `test_sin_el_permiso_de_registrar` |
| 1.1 permiso (cobrar) | `views/registro.py`:297, condición negada | Detectado | `test_sin_el_permiso_de_registrar` |
| 1.2 cargado: lista | `forms.py`:60, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/agregar/` |
| 1.2 cargado: cantidad finita y tope | `forms.py`:75, condición negada | Detectado | `test_lo_cargado_alterado_fuera_de_rango[un_millon]` |
| 1.2 cargado roto al agregar | `views/registro.py`:196, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/agregar/` |
| 1.3 agregar: formulario | `views/registro.py`:198, condición negada | Detectado | `test_agregar_con_numeros_fuera_de_rango` |
| 1.4 hay productos (armar) | `models.py`:527, condición negada | Detectado | `test_sin_productos_no_se_arma` |
| 1.4 hay productos (formulario) | `forms.py`:206, condición negada | Detectado | `test_una_venta_incompleta_no_crea_la_orden[sin_productos]` |
| 1.5 producto existe | `models.py`:542, condición negada | Detectado | `test_un_codigo_que_no_existe` |
| 1.6 precio de venta | `models.py`:546, condición negada | Detectado | `test_un_producto_sin_precio_de_venta` |
| 1.7 cantidad > 0 | `models.py`:548, condición negada | Detectado | `test_cantidades_invalidas[TOR001-0]` |
| 1.7 cantidad entera | `models.py`:550, condición negada | Detectado | `test_cantidades_invalidas[TOR001-1.5]` |
| 1.7 cantidad dos decimales | `models.py`:552, condición negada | Detectado | `test_cantidades_invalidas[CEM001F-2.555]` |
| 1.8 stock | `models.py`:554, condición negada | Detectado | `test_mas_que_el_stock[TOR001-41-40]` |
| 1.9 tope del total | `models.py`:587, condición negada | Detectado | `test_agregar_con_numeros_fuera_de_rango` |
| 1.10 método y comentario | `views/registro.py`:234, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/confirmar/` |
| 1.11 armado después del control | `views/registro.py`:247, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/confirmar/` |
| 1.12 comprobante roto | `views/registro.py`:300, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/cobrar/` |
| 1.12 comprobante vencido | `views/registro.py`:302, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/cobrar/` |
| 1.13 doble clic (vista) | `views/registro.py`:321, condición negada | Detectado | `test_el_mismo_cobro_dos_veces` |
| 1.13 doble clic (modelo) | `models.py`:656, condición negada | Detectado | `test_la_misma_clave_no_registra_dos_ventas` |
| 1.14 casilla | `views/registro.py`:326, condición negada | Detectado | `test_sin_la_casilla_no_se_registra` |
| 1.15 la venta cambió (modelo) | `models.py`:661, condición negada | Detectado | `test_una_venta_cambiada_no_deja_entradas` |
| 1.15/17 rechazo del registro | `views/registro.py`:359, el except no atrapa | Detectado | `test_si_la_venta_cambio_se_muestra_de_nuevo` |
| 1.16 cambió y no se puede armar | `views/registro.py`:370, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/cobrar/` |
| 1.17 errores en la carga | `views/registro.py`:75, condición negada | Detectado | `test_sin_stock_al_confirmar_el_cobro` |
| 1.18 falla inesperada | `views/registro.py`:373, el except no atrapa | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Registro de venta (Total $ 358,40 en efectivo).` |
| 1.19 fraccionado | `models.py`:716, condición negada | Detectado | `test_registra_la_venta` |
| 1.20 item con descuento (historial) | `models.py`:1190, condición negada | Detectado | `test_un_producto_partido_registra_dos_entradas` |
| 1.20 descuento por expiración (historial) | `models.py`:1193, condición negada | Detectado | `test_un_producto_partido_registra_dos_entradas` |

### 2. Cobrar una venta con Mercado Pago

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 2.1 permiso | `views/cobro.py`:158, condición negada | Detectado | `test_sin_el_permiso_de_registrar` |
| 2.2 efectivo o Mercado Pago | `views/registro.py`:243, condición negada | Detectado | `test_crea_la_orden_y_muestra_el_qr` |
| 2.4 la orden no es válida | `models.py`:1360, control salteado | Detectado | `test_con_errores_no_aparta_nada[comentario]` |
| 2.6 lotes apartados | `models.py`:1373, condición negada | Detectado | `test_aparta_el_stock_y_guarda_sus_datos` |
| 2.8 orden del cajero (consulta) | `views/cobro.py`:161, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/cobro/estado/` |
| 2.8 orden del cajero (cancelar) | `views/cobro.py`:175, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/cobro/cancelar/` |
| 2.9 pasarela simulada | `views/cobro.py`:194, condición negada | Detectado | `test_sin_la_pasarela_simulada` |
| 2.10 consulta: pendiente | `views/cobro.py`:132, condición negada | Detectado | `test_cancelar_el_cobro` |
| 2.10 consulta: aprobada | `views/cobro.py`:134, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/cobro/cancelar/` |
| 2.11 firma | `views/cobro.py`:91, condición negada | Detectado | `test_rechaza_los_avisos_sin_una_firma_valida[sin_firma]` |
| 2.12 cuerpo JSON | `views/cobro.py`:96, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/pasarela/aviso/` |
| 2.12 formulario del aviso | `views/cobro.py`:100, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/pasarela/aviso/` |
| 2.12 la orden existe | `views/cobro.py`:104, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/pasarela/aviso/` |
| 2.13 rechazado o aprobado | `views/cobro.py`:108, condición negada | Detectado | `test_pago_rechazado[simulacion]` |
| 2.14 ya no pendiente (aprobar) | `models.py`:1462, condición negada | Detectado | `test_una_orden_que_no_esta_pendiente[Aprobada]` |
| 2.15 pasó el plazo | `models.py`:1465, condición negada | Detectado | `test_limite_del_plazo[59-True]` |
| 2.16 falla al aprobar (webhook) | `views/cobro.py`:115, el except no atrapa | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Registro de venta (Total $ 358,40 con Mercado Pago).` |
| 2.16 falla al aprobar (simulación) | `views/cobro.py`:203, condición negada | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Registro de venta (Total $ 358,40 con Mercado Pago).` |
| 2.17 estado de terminar | `models.py`:1509, condición negada | Detectado | `test_cancelar_dos_veces_devuelve_una_vez` |
| 2.17 ya no pendiente (terminar) | `models.py`:1513, condición negada | Detectado | `test_cancelar_dos_veces_devuelve_una_vez` |
| 2.17 cancelar una orden terminada | `views/cobro.py`:179, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/registrar/cobro/cancelar/` |
| 2.19 orden bloqueada | `models.py`:1565, condición negada | Detectado | `test_saltea_lo_bloqueado_sin_esperar[la_orden]` |
| 2.19 falla de la tarea | `models.py`:1568, el except no atrapa | Detectado | `test_sigue_si_una_falla_y_no_anuncia` |

### 3. Anular una venta

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 3.1 permiso | `views/anulacion.py`:45, condición negada | Detectado | `test_sin_el_permiso_de_anular` |
| 3.2 la venta existe | `views/anulacion.py`:49, condición negada | Detectado | `test_anulada_por_otro_durante_la_confirmacion` |
| 3.3 ya anulada (pantalla) | `views/anulacion.py`:51, condición negada | Detectado | `test_anulada_por_otro_durante_la_confirmacion` |
| 3.4 plazo (pantalla) | `views/anulacion.py`:53, condición negada | Detectado | `test_anulada_por_otro_durante_la_confirmacion` |
| 3.5 formulario (aceptar) | `views/anulacion.py`:97, condición negada | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/1/anular/confirmar/` |
| 3.5 formulario (confirmar) | `views/anulacion.py`:149, condición negada | Detectado | `test_con_datos_invalidos[confirmar_alterado]` |
| 3.6 ya anulada (modelo) | `models.py`:784, condición negada | Detectado | `test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos[ya_anulada]` |
| 3.6 rechazo del modelo (vista) | `views/anulacion.py`:161, el except no atrapa | Detectado | `test_anulada_entre_el_control_y_la_anulacion` |
| 3.7 plazo (modelo) | `models.py`:786, condición negada | Detectado | `test_dentro_del_plazo[dia0]` |
| 3.8 razón | `models.py`:792, condición negada | Detectado | `test_anular_con_perdida[Mercader\xeda defectuosa]` |
| 3.9 datos válidos | `models.py`:797, control salteado | Detectado | `test_notas_demasiado_largas` |
| 3.9 vuelve a sus datos | `models.py`:799, el except no atrapa | Detectado | `test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos[razon]` |
| 3.10 falla inesperada | `views/anulacion.py`:163, el except no atrapa | Detectado | `ERROR    apps.comun.operaciones:operaciones.py:55 Falló la operación Anulación de venta (VTA-00000001).` |

### 4. Confirmar una reserva

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 4.1 permiso | `views/reservas.py`:246, condición negada | Detectado | `test_acceso_al_cobro_de_la_reserva` |
| 4.2 cobro en curso (pantalla) | `views/reservas.py`:253, condición negada | Detectado | `test_volver_al_cobro_en_curso` |
| 4.2 cobro en curso (modelo) | `models.py`:165, condición negada | Detectado | `test_la_reserva_con_un_cobro_en_curso` |
| 4.3 lo que impide (pantalla) | `views/reservas.py`:229, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/reservas/1/confirmar/cobro/` |
| 4.3 anulada | `models.py`:160, condición negada | Detectado | `test_una_reserva_que_ya_no_esta_pendiente` |
| 4.3 confirmada | `models.py`:162, condición negada | Detectado | `test_una_reserva_que_ya_no_esta_pendiente` |
| 4.3 obsoleta | `models.py`:221, condición negada | Detectado | `test_una_reserva_obsoleta_no_se_confirma_se_cancela` |
| 4.3 stock | `models.py`:189, condición negada | Detectado | `test_no_hay_stock_suficiente` |
| 4.4 método válido | `views/reservas.py`:277, condición negada | Detectado | `test_aceptar_pide_el_cobro_y_volver_regresa` |
| 4.4 método alterado al registrar | `views/reservas.py`:329, condición negada | Detectado | `test_datos_alterados_al_confirmar` |
| 4.5 efectivo o Mercado Pago | `views/reservas.py`:279, condición negada | Detectado | `test_aceptar_con_mercado_pago_crea_la_orden_y_muestra_el_cobro` |
| 4.6 casilla | `views/reservas.py`:328, condición negada | Detectado | `test_confirmar_el_cobro_registra_la_venta` |
| 4.7 estado bajo bloqueo | `models.py`:260, control salteado | Detectado | `test_dos_confirmaciones_simultaneas` |
| 4.7 rechazo al registrar (vista) | `views/reservas.py`:335, el except no atrapa | Detectado | `ERROR    apps.ventas.views.reservas:reservas.py:338 No se pudo confirmar la reserva RVA-00000001.` |
| 4.8 stock y lote bajo bloqueo | `models.py`:261, control salteado | Detectado | `test_lo_que_cambia_entre_el_control_y_la_confirmacion` |
| 4.8 el lote alcanza | `models.py`:198, condición negada | Detectado | `test_no_hay_stock_suficiente` |
| 4.9 item con lote (controlar) | `models.py`:192, condición negada | Detectado | `test_el_item_sin_lote_de_un_producto_con_lotes` |
| 4.9 item con lote (apartar) | `models.py`:334, condición negada | Detectado | `test_la_orden_de_un_item_sin_lote_de_un_producto_con_lotes` |
| 4.12 falla al registrar | `views/reservas.py`:337, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/reservas/1/confirmar/aplicar/` |
| 4.12 falla al crear la orden | `views/reservas.py`:286, el except no atrapa | Detectado | `ERROR    django.request:log.py:249 Internal Server Error: /ventas/reservas/1/confirmar/cobro/` |
| 4.13 orden de una reserva | `views/cobro.py`:42, condición negada | Detectado | `test_simular_el_pago_aprobado` |
| 4.13 orden ya aprobada | `views/cobro.py`:56, el except no atrapa | Detectado | `ERROR    apps.ventas.views.cobro:cobro.py:59 No se pudo confirmar la reserva RVA-00000003.` |

### 5. La cancelación automática de las reservas

| Decisión | Dónde y cómo | Resultado | La prueba que falla |
|---|---|---|---|
| 5.1 hay pendientes | `servicios.py`:161, condición negada | Detectado | `test_termina_el_periodo_de_un_plazo` |
| 5.2 descuento por plazo | `servicios.py`:120, condición negada | Detectado | `test_la_venta_de_un_fraccionado_que_termina_un_lote` |
| 5.3 el plazo se aplica | `servicios.py`:121, condición negada | Detectado | `test_la_tarea_diaria` |
| 5.4 expiración obsoleta | `servicios.py`:132, condición negada | Detectado | `test_la_venta_de_un_fraccionado_que_termina_un_lote` |
| 5.6 bloqueada: no pendiente o cobro en curso | `servicios.py`:172, condición negada | Detectado | `test_revisar_dos_veces_no_repite_la_cancelacion` |

## 2. Observaciones

- No se mutaron las decisiones que no son una rama del código de ventas: la reposición por umbral (inventario), vencer antes las órdenes pasadas de plazo (una llamada), la espera por la última unidad (un bloqueo, que prueba CP-717 con dos conexiones), la devolución de los lotes (un recorrido), el lote de otro producto (un filtro de la consulta), la cancelación de las otras reservas (una llamada) y el correo (clientes). Las verifica su caso de caja negra.
- La rama del item de reserva sin descuento no se puede recorrer: queda como protección.
- No hubo que cambiar ninguna prueba.
