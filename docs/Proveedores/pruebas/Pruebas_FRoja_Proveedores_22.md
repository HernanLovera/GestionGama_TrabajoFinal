# Pruebas — Fase roja 22 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: paso 8, la respuesta del proveedor (CU-33, D-954 a D-962) |
| **Pruebas** | CP-1722 a CP-1733, en `test_models.py` (sección 18); CP-1734 a CP-1750, en `test_vistas_respuesta.py` (nuevo) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_21.md](Pruebas_FRoja_Proveedores_21.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 407 a 429, 18/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores`.

## 2. Resumen

**55 fallan y 507 pasan.** Las que pasan son todas las anteriores del módulo; las nuevas fallan todas, y solo por lo que falta implementar:

| Pruebas | Por qué fallan |
|---|---|
| CP-1722 a CP-1733 (modelo) | `RespuestaProveedor` todavía no tiene los métodos `abrir` ni `responder`. |
| CP-1734 a CP-1750 (página y recorridos) | No existen las direcciones de la página (`proveedores:responder_consulta`, `confirmar_respuesta`, `aplicar_respuesta` y `cancelar_respuesta`). |

## 3. Detalle

| Archivo | Clase | Prueba | Por qué falla |
|---|---|---|---|
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_valido` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_justo_al_vencer_todavia_vale` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_que_no_es_valido[inexistente]` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_que_no_es_valido[no_enviado]` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_que_no_es_valido[proveedor_de_baja]` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_ya_utilizado` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_vencido[pasadas_las_48_horas]` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_vencido[consulta_finalizada]` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_respondido_y_vencido` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestAbrirElEnlace` | `test_dado_de_baja_y_respondido` | `RespuestaProveedor` no tiene el método `abrir`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_registrar_la_respuesta` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_un_producto_no_disponible` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_sin_nada_disponible_queda_sin_oferta` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_el_precio_de_un_no_disponible_se_ignora` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[sin_disponibilidad]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[falta_un_producto]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[sin_precio]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[precio_cero]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[precio_negativo]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[tres_decimales]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[precio_mayor_al_maximo]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_totales_que_superan_el_maximo[total_de_un_producto]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_totales_que_superan_el_maximo[suma_de_la_respuesta]` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_la_suma_justo_en_el_maximo` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_con_un_enlace_no_enviado` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_con_un_enlace_vencido` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_con_un_enlace_ya_usado` | `RespuestaProveedor` no tiene el método `responder`. |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_la_pagina` | No existe la dirección `proveedores:responder_consulta`. |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_la_tabla_y_el_script` | No existe la dirección `proveedores:responder_consulta`. |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_un_enlace_que_no_se_puede_usar[inexistente]` | No existe la dirección `proveedores:responder_consulta`. |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_un_enlace_que_no_se_puede_usar[ya_respondido]` | No existe la dirección `proveedores:aplicar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_un_enlace_que_no_se_puede_usar[vencido]` | No existe la dirección `proveedores:responder_consulta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_sin_marcar_la_disponibilidad` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[vacio]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[texto]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[cero]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[negativo]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[tres_decimales]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[mayor_al_maximo]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_el_total_de_un_producto_demasiado_grande` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_la_suma_de_la_respuesta_demasiado_grande` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_lo_que_el_servidor_no_recibe` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLaConfirmacion` | `test_enviar_respuesta_pide_la_confirmacion` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestLaConfirmacion` | `test_sin_productos_disponibles` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_aceptar_registra_y_anuncia` | No existe la dirección `proveedores:aplicar_respuesta`. |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_respondido_desde_otra_pestana_entre_los_pasos` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_vencido_entre_los_pasos` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_aceptar_con_datos_alterados[sin_disponibilidad]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_aceptar_con_datos_alterados[precio_cero]` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_falla_inesperada_al_registrar` | No existe la dirección `proveedores:aplicar_respuesta`. |
| `test_vistas_respuesta.py` | `TestCancelar` | `test_cancelar_no_gasta_el_enlace` | No existe la dirección `proveedores:cancelar_respuesta`. |
| `test_vistas_respuesta.py` | `TestSeguridad` | `test_sin_el_token_de_seguridad_se_rechaza` | No existe la dirección `proveedores:confirmar_respuesta`. |
| `test_vistas_respuesta.py` | `TestRecorridos` | `test_de_la_consulta_manual_a_la_respuesta_guardada` | No existe la dirección `proveedores:responder_consulta`. |
| `test_vistas_respuesta.py` | `TestRecorridos` | `test_recorrido_completo_de_la_respuesta_de_una_consulta` | No existe la dirección `proveedores:responder_consulta`. |
| `test_models.py` | `TestRespuestasSimultaneas` | `test_dos_respuestas_con_el_mismo_enlace` | `RespuestaProveedor` no tiene el método `responder`. |
