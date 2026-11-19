# Pruebas — Fase verde 16 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: paso 8, la respuesta del proveedor (CU-33, D-954 a D-962) |
| **Pruebas** | CP-1722 a CP-1750 |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_22.md](Pruebas_FRoja_Proveedores_22.md) |
| **Implementación** | [IMPL-166](../implementaciones/IMPL-166_respuesta_del_proveedor.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (18/11/2026), con el botón Cancelar como un enlace, igual que en la reserva (pedido del autor), y CP-1734 ajustado a eso. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2192 pasan, 5 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1222 pasan, 2 omitidas).

**3414 pasan, 0 fallan y 7 omitidas.** Pasan las 55 que fallaban en la fase roja; las omitidas son las de siempre (las que esperan el módulo de pedidos). Los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas del paso 8

| Archivo | Clase | Prueba | Resultado |
|---|---|---|---|
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_valido` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_justo_al_vencer_todavia_vale` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_que_no_es_valido[inexistente]` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_que_no_es_valido[no_enviado]` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_que_no_es_valido[proveedor_de_baja]` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_ya_utilizado` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_vencido[pasadas_las_48_horas]` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_un_enlace_vencido[consulta_finalizada]` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_respondido_y_vencido` | PASÓ |
| `test_models.py` | `TestAbrirElEnlace` | `test_dado_de_baja_y_respondido` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_registrar_la_respuesta` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_un_producto_no_disponible` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_sin_nada_disponible_queda_sin_oferta` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_el_precio_de_un_no_disponible_se_ignora` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[sin_disponibilidad]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[falta_un_producto]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[sin_precio]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[precio_cero]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[precio_negativo]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[tres_decimales]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_datos_que_no_se_aceptan[precio_mayor_al_maximo]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_totales_que_superan_el_maximo[total_de_un_producto]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_los_totales_que_superan_el_maximo[suma_de_la_respuesta]` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_la_suma_justo_en_el_maximo` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_con_un_enlace_no_enviado` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_con_un_enlace_vencido` | PASÓ |
| `test_models.py` | `TestRegistrarLaRespuesta` | `test_con_un_enlace_ya_usado` | PASÓ |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_la_pagina` | PASÓ |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_la_tabla_y_el_script` | PASÓ |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_un_enlace_que_no_se_puede_usar[inexistente]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_un_enlace_que_no_se_puede_usar[ya_respondido]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLaPagina` | `test_un_enlace_que_no_se_puede_usar[vencido]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_sin_marcar_la_disponibilidad` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[vacio]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[texto]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[cero]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[negativo]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[tres_decimales]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_los_errores_del_precio_unitario[mayor_al_maximo]` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_el_total_de_un_producto_demasiado_grande` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_la_suma_de_la_respuesta_demasiado_grande` | PASÓ |
| `test_vistas_respuesta.py` | `TestLosErrores` | `test_lo_que_el_servidor_no_recibe` | PASÓ |
| `test_vistas_respuesta.py` | `TestLaConfirmacion` | `test_enviar_respuesta_pide_la_confirmacion` | PASÓ |
| `test_vistas_respuesta.py` | `TestLaConfirmacion` | `test_sin_productos_disponibles` | PASÓ |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_aceptar_registra_y_anuncia` | PASÓ |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_respondido_desde_otra_pestana_entre_los_pasos` | PASÓ |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_vencido_entre_los_pasos` | PASÓ |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_aceptar_con_datos_alterados[sin_disponibilidad]` | PASÓ |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_aceptar_con_datos_alterados[precio_cero]` | PASÓ |
| `test_vistas_respuesta.py` | `TestElRegistro` | `test_falla_inesperada_al_registrar` | PASÓ |
| `test_vistas_respuesta.py` | `TestCancelar` | `test_cancelar_no_gasta_el_enlace` | PASÓ |
| `test_vistas_respuesta.py` | `TestSeguridad` | `test_sin_el_token_de_seguridad_se_rechaza` | PASÓ |
| `test_vistas_respuesta.py` | `TestRecorridos` | `test_de_la_consulta_manual_a_la_respuesta_guardada` | PASÓ |
| `test_vistas_respuesta.py` | `TestRecorridos` | `test_recorrido_completo_de_la_respuesta_de_una_consulta` | PASÓ |
| `test_models.py` | `TestRespuestasSimultaneas` | `test_dos_respuestas_con_el_mismo_enlace` | PASÓ |
