# Pruebas — Fase verde 4 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 3, pantalla de descuentos |
| **Pruebas** | Todas las del proyecto; detalle de CP-352 a CP-369 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_5.md](Pruebas_FRoja_Descuentos_5.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-054): la vista de la pantalla de descuentos, sus plantillas, el permiso `descuentos.ver_descuentos`, el botón del menú según el permiso y el método `Descuento.precio_rebajado(producto)`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **872** |
| Pasaron (`.`) | **863** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

## 2. Casos del paso 3

| CP | Caso | Resultado |
|---|---|---|
| CP-352 | `test_sin_sesion_se_pide_iniciar_sesion` | PASÓ |
| CP-353 | `test_sin_el_permiso_de_ver_los_descuentos` | PASÓ |
| CP-354 | `test_boton_del_menu_segun_el_permiso[False]` | PASÓ |
| CP-354 | `test_boton_del_menu_segun_el_permiso[True]` | PASÓ |
| CP-355 | `test_pestana_por_plazo[None]` | PASÓ |
| CP-355 | `test_pestana_por_plazo[otra]` | PASÓ |
| CP-355 | `test_pestana_por_plazo[plazo]` | PASÓ |
| CP-356 | `test_pestana_por_expiracion` | PASÓ |
| CP-357 | `test_datos_de_cada_descuento_por_plazo` | PASÓ |
| CP-358 | `test_datos_de_cada_descuento_por_expiracion` | PASÓ |
| CP-359 | `test_indicador_de_la_duracion[hoy_dentro_del_rango-descuento aplic\xe1ndose]` | PASÓ |
| CP-359 | `test_indicador_de_la_duracion[hoy_fuera_del_rango-fuera del rango de fechas]` | PASÓ |
| CP-359 | `test_indicador_de_la_duracion[inactivo-plazo desactivado]` | PASÓ |
| CP-360 | `test_paginacion_y_total` | PASÓ |
| CP-361 | `test_total_en_singular` | PASÓ |
| CP-362 | `test_sin_resultados` | PASÓ |
| CP-363 | `test_la_lista_no_modifica_los_lotes` | PASÓ |
| CP-364 | `test_filtrar_por_estado[expiracion-Activo-esperados4]` | PASÓ |
| CP-364 | `test_filtrar_por_estado[expiracion-Inactivo-esperados5]` | PASÓ |
| CP-364 | `test_filtrar_por_estado[expiracion-None-esperados6]` | PASÓ |
| CP-364 | `test_filtrar_por_estado[plazo-Activo-esperados0]` | PASÓ |
| CP-364 | `test_filtrar_por_estado[plazo-Inactivo-esperados1]` | PASÓ |
| CP-364 | `test_filtrar_por_estado[plazo-None-esperados2]` | PASÓ |
| CP-364 | `test_filtrar_por_estado[plazo-activos-esperados3]` | PASÓ |
| CP-365 | `test_buscar_por_nombre[   -esperados4]` | PASÓ |
| CP-365 | `test_buscar_por_nombre[-esperados3]` | PASÓ |
| CP-365 | `test_buscar_por_nombre[VERANO-esperados1]` | PASÓ |
| CP-365 | `test_buscar_por_nombre[Verano-esperados0]` | PASÓ |
| CP-365 | `test_buscar_por_nombre[vier-esperados2]` | PASÓ |
| CP-366 | `test_los_filtros_se_combinan[parametros0-esperados0]` | PASÓ |
| CP-366 | `test_los_filtros_se_combinan[parametros1-esperados1]` | PASÓ |
| CP-366 | `test_los_filtros_se_combinan[parametros2-esperados2]` | PASÓ |
| CP-366 | `test_los_filtros_se_combinan[parametros3-esperados3]` | PASÓ |
| CP-366 | `test_los_filtros_se_combinan[parametros4-esperados4]` | PASÓ |
| CP-367 | `test_busqueda_sin_boton` | PASÓ |
| CP-368 | `test_las_consultas_no_se_anuncian` | PASÓ |
| CP-369 | `test_precio_rebajado_con_el_porcentaje_del_descuento` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 5 pasan. El resto del proyecto no cambió.
