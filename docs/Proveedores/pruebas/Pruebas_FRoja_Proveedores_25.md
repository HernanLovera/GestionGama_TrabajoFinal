# Pruebas — Fase roja 25 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores: paso 9, el cierre, el análisis y finalizar la consulta (CU-34, D-975 a D-984) |
| **Pruebas** | CP-1794 a CP-1804 (`test_models.py`, sección 21); CP-1805 a CP-1812 (`test_vistas_consultas.py`, secciones 47 a 50); los adaptados CP-1418, CP-1581 paso 2 y la hora de las pruebas de la pestaña |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_24.md](Pruebas_FRoja_Proveedores_24.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 475 a 495, 19/11/2026). La tarea `cerrar-consultas-vencidas` ya está programada en `config/settings/base.py` (la agregó el autor). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores`.

## 2. Resumen

**27 fallan o dan error y 632 pasan.** Las que pasan son las demás del módulo (las de la pestaña, con la hora fija del 14/11/2026); las que fallan, todas por lo que falta implementar: el estado Respondida, el cierre (al responder el último y a las 48 horas), el análisis, finalizar, la tarea, el correo y la ventana.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `TestElCierreDeLaConsulta::test_se_cierra_al_responder_el_ultimo` | falla | El estado Respondida todavía no es válido. |
| `TestElCierreDeLaConsulta::test_no_se_espera_a_un_proveedor_sin_correo` | falla | El estado Respondida todavía no es válido. |
| `TestElCierreDeLaConsulta::test_sin_ofertas_se_finaliza_sola` | falla | La consulta no se cierra al responder el último proveedor (sigue Pendiente, sin aviso ni correo). |
| `TestElCierreDeLaConsulta::test_a_las_48_horas` | falla | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestElCierreDeLaConsulta::test_a_las_48_horas_sin_respuestas` | falla | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestElCierreDeLaConsulta::test_las_que_no_se_cierran` | falla | El estado Respondida todavía no es válido. |
| `TestElAnalisis::test_el_analisis` | falla | No existe `consulta.analisis()`. |
| `TestElAnalisis::test_el_empate_por_nombre` | falla | No existe `consulta.analisis()`. |
| `TestFinalizarLaConsulta::test_finalizar` | falla | No existe `consulta.finalizar()`. |
| `TestFinalizarLaConsulta::test_respondida_cuenta_como_pendiente` | falla | El estado Respondida todavía no es válido. |
| `TestLaTareaYElCorreo::test_la_tarea_programada` | falla | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestLaTareaYElCorreo::test_el_correo` | falla | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestLaTareaYElCorreo::test_el_correo_de_una_automatica` | falla | La consulta no se cierra al responder el último proveedor (sigue Pendiente, sin aviso ni correo). |
| `TestLaTareaYElCorreo::test_si_falla_el_correo` | falla | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestLaTareaYElCorreo::test_el_correo_con_uno_que_no_recibio_la_consulta` | falla | La consulta no se cierra al responder el último proveedor (sigue Pendiente, sin aviso ni correo). |
| `TestConsulta::test_estados_validos[Respondida]` | falla | El estado Respondida todavía no es válido. |
| `TestLaPantalla::test_la_barra_y_las_columnas` | falla | La consulta no se cierra al responder el último proveedor (sigue Pendiente, sin aviso ni correo). |
| `TestLaPestanaConElEstadoNuevo::test_la_pestana_cierra_las_vencidas` | falla | La consulta no se cierra al responder el último proveedor (sigue Pendiente, sin aviso ni correo). |
| `TestLaPestanaConElEstadoNuevo::test_el_filtro_y_ver_con_respondida` | error | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestLaVentanaDelAnalisis::test_el_analisis` | error | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestLaVentanaDelAnalisis::test_sin_el_boton_de_finalizar` | error | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestLaVentanaDelAnalisis::test_sin_ofertas` | falla | No existe la dirección `proveedores:respuestas_consulta`. |
| `TestLaVentanaDelAnalisis::test_lo_que_no_se_puede_ver` | falla | No existe la dirección `proveedores:respuestas_consulta`. |
| `TestFinalizarDesdeLaPantalla::test_finalizar` | error | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestFinalizarDesdeLaPantalla::test_el_empleado_no_puede_finalizar` | error | No existe el cierre de las consultas vencidas (`Consulta.cerrar_vencidas` y su tarea). |
| `TestElRecorridoDeLaComparacion::test_recorrido_completo_de_la_comparacion_de_respuestas` | falla | La consulta no se cierra al responder el último proveedor (sigue Pendiente, sin aviso ni correo). |
| `TestDosCierresSimultaneos::test_se_cierra_una_sola_vez` | falla | La consulta no se cierra al responder el último proveedor (sigue Pendiente, sin aviso ni correo). |
