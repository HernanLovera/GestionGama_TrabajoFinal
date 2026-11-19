# Pruebas — Fase verde 19 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores: paso 9, el cierre, el análisis y finalizar la consulta (CU-34, D-975 a D-984) |
| **Pruebas** | CP-1794 a CP-1812 y los casos adaptados (CP-1418, CP-1581 paso 2 y la hora de las pruebas de la pestaña) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_25.md](Pruebas_FRoja_Proveedores_25.md) |
| **Implementación** | [IMPL-169](../implementaciones/IMPL-169_cierre_y_comparacion.md) |
| **Cambios en el proyecto** | La implementación y la migración `proveedores/0008_consulta_respondida`, aplicada en desarrollo con respaldo (`respaldos/gamagestion_antes_consulta_respondida_20261119.dump`), aprobadas por el autor (19/11/2026). |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2192 pasan, 5 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1319 pasan, 2 omitidas).

**3511 pasan, 0 fallan y 7 omitidas.** Pasan las 27 que fallaban o daban error en la fase roja; las omitidas son las de siempre. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Clase | Prueba | Resultado |
|---|---|---|---|
| `test_models.py` | `TestElCierreDeLaConsulta` | `test_se_cierra_al_responder_el_ultimo` | PASÓ |
| `test_models.py` | `TestElCierreDeLaConsulta` | `test_no_se_espera_a_un_proveedor_sin_correo` | PASÓ |
| `test_models.py` | `TestElCierreDeLaConsulta` | `test_sin_ofertas_se_finaliza_sola` | PASÓ |
| `test_models.py` | `TestElCierreDeLaConsulta` | `test_a_las_48_horas` | PASÓ |
| `test_models.py` | `TestElCierreDeLaConsulta` | `test_a_las_48_horas_sin_respuestas` | PASÓ |
| `test_models.py` | `TestElCierreDeLaConsulta` | `test_las_que_no_se_cierran` | PASÓ |
| `test_models.py` | `TestElAnalisis` | `test_el_analisis` | PASÓ |
| `test_models.py` | `TestElAnalisis` | `test_el_empate_por_nombre` | PASÓ |
| `test_models.py` | `TestFinalizarLaConsulta` | `test_finalizar` | PASÓ |
| `test_models.py` | `TestFinalizarLaConsulta` | `test_respondida_cuenta_como_pendiente` | PASÓ |
| `test_models.py` | `TestLaTareaYElCorreo` | `test_la_tarea_programada` | PASÓ |
| `test_models.py` | `TestLaTareaYElCorreo` | `test_el_correo` | PASÓ |
| `test_models.py` | `TestLaTareaYElCorreo` | `test_el_correo_de_una_automatica` | PASÓ |
| `test_models.py` | `TestLaTareaYElCorreo` | `test_si_falla_el_correo` | PASÓ |
| `test_models.py` | `TestLaTareaYElCorreo` | `test_el_correo_con_uno_que_no_recibio_la_consulta` | PASÓ |
| `test_vistas_consultas.py` | `TestLaPestanaConElEstadoNuevo` | `test_la_pestana_cierra_las_vencidas` | PASÓ |
| `test_vistas_consultas.py` | `TestLaPestanaConElEstadoNuevo` | `test_el_filtro_y_ver_con_respondida` | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDelAnalisis` | `test_el_analisis` | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDelAnalisis` | `test_sin_el_boton_de_finalizar` | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDelAnalisis` | `test_sin_ofertas` | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDelAnalisis` | `test_lo_que_no_se_puede_ver` | PASÓ |
| `test_vistas_consultas.py` | `TestFinalizarDesdeLaPantalla` | `test_finalizar` | PASÓ |
| `test_vistas_consultas.py` | `TestFinalizarDesdeLaPantalla` | `test_el_empleado_no_puede_finalizar` | PASÓ |
| `test_vistas_consultas.py` | `TestElRecorridoDeLaComparacion` | `test_recorrido_completo_de_la_comparacion_de_respuestas` | PASÓ |
| `test_models.py` | `TestDosCierresSimultaneos` | `test_se_cierra_una_sola_vez` | PASÓ |
