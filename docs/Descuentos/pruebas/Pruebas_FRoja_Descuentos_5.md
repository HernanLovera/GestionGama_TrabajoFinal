# Pruebas — Fase roja 5 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 19 y 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 3, pantalla de descuentos (lista, filtro por estado y búsqueda por nombre, CU-94 y CU-95) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_descuentos.py` (CP-352 a CP-368) y CP-369 en `apps/descuentos/tests/test_models.py` |
| **Documentos de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md), [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_3.md](Pruebas_FVerde_Descuentos_3.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. Las dos ejecuciones se hicieron en copias. |

---

## 1. Método

**Ejecución 1.** La pantalla de descuentos ya tenía una implementación anterior (que además usaba los nombres del modelo anterior). Para ver cada prueba fallar por su regla, en una copia se vació la vista `descuentos` (incluido su control de sesión): devuelve una respuesta vacía.

**Ejecución 2.** CP-369 se agregó después, por un hallazgo de la verificación por mutación (M10: nada verificaba el redondeo del precio rebajado). Se lo vio fallar en una copia con esa mutación aplicada.

## 2. Ejecución 1: pantalla de descuentos (copia con la vista vaciada)

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 36 |
| Pasaron | 3 |
| Fallaron | 33 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-352 | `test_sin_sesion_se_pide_iniciar_sesion` | FALLÓ | `assert 200 == 302` |
| CP-353 | `test_sin_el_permiso_de_ver_los_descuentos` | FALLÓ | `AssertionError: assert 'no tiene acceso' in ''` |
| CP-354 | `test_boton_del_menu_segun_el_permiso[False]` | PASÓ | — |
| CP-354 | `test_boton_del_menu_segun_el_permiso[True]` | FALLÓ | `assert ('data-etiqueta="descuentos"' in '') is True` |
| CP-355 | `test_pestana_por_plazo[None]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-355 | `test_pestana_por_plazo[otra]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-355 | `test_pestana_por_plazo[plazo]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-356 | `test_pestana_por_expiracion` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-357 | `test_datos_de_cada_descuento_por_plazo` | FALLÓ | `AssertionError: verano` |
| CP-358 | `test_datos_de_cada_descuento_por_expiracion` | FALLÓ | `AssertionError: vencimiento latex` |
| CP-359 | `test_indicador_de_la_duracion[hoy_dentro_del_rango-descuento aplic\xe1ndose]` | FALLÓ | `AssertionError: assert 'descuento aplicándose' in ''` |
| CP-359 | `test_indicador_de_la_duracion[hoy_fuera_del_rango-fuera del rango de fechas]` | FALLÓ | `AssertionError: assert 'fuera del rango de fechas' in ''` |
| CP-359 | `test_indicador_de_la_duracion[inactivo-plazo desactivado]` | FALLÓ | `AssertionError: assert 'plazo desactivado' in ''` |
| CP-360 | `test_paginacion_y_total` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-361 | `test_total_en_singular` | FALLÓ | `AssertionError: assert '1 descuento' in ''` |
| CP-362 | `test_sin_resultados` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-363 | `test_la_lista_no_modifica_los_lotes` | PASÓ | — |
| CP-364 | `test_filtrar_por_estado[expiracion-Activo-esperados4]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-364 | `test_filtrar_por_estado[expiracion-Inactivo-esperados5]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-364 | `test_filtrar_por_estado[expiracion-None-esperados6]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-364 | `test_filtrar_por_estado[plazo-Activo-esperados0]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-364 | `test_filtrar_por_estado[plazo-Inactivo-esperados1]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-364 | `test_filtrar_por_estado[plazo-None-esperados2]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-364 | `test_filtrar_por_estado[plazo-activos-esperados3]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-365 | `test_buscar_por_nombre[   -esperados4]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-365 | `test_buscar_por_nombre[-esperados3]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-365 | `test_buscar_por_nombre[VERANO-esperados1]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-365 | `test_buscar_por_nombre[Verano-esperados0]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-365 | `test_buscar_por_nombre[vier-esperados2]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-366 | `test_los_filtros_se_combinan[parametros0-esperados0]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-366 | `test_los_filtros_se_combinan[parametros1-esperados1]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-366 | `test_los_filtros_se_combinan[parametros2-esperados2]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-366 | `test_los_filtros_se_combinan[parametros3-esperados3]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-366 | `test_los_filtros_se_combinan[parametros4-esperados4]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-367 | `test_busqueda_sin_boton` | FALLÓ | `assert 'name="q"' in ''` |
| CP-368 | `test_las_consultas_no_se_anuncian` | PASÓ | — |

Los casos que pasan lo hacen porque la vista vaciada no muestra nada: el menú sin el botón para quien no tiene el permiso (CP-354, segundo caso), la lista que no modifica los lotes (CP-363) y las consultas que no se anuncian (CP-368). Sus reglas quedan verificadas por la mutación (M03 y M17).

## 3. Ejecución 2: CP-369 (copia con el redondeo hacia abajo)

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-369 | `test_precio_rebajado_con_el_porcentaje_del_descuento` | FALLÓ | `AssertionError: assert Decimal('1120.04') == Decimal('1120.05')` |

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_4.md`).
