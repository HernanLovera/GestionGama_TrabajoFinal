# Pruebas — Fase verde 5 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 4, el catálogo de precios (D-825 a D-844) |
| **Pruebas** | `apps/proveedores/tests/test_catalogo.py` (CP-1485 a CP-1503) y `apps/proveedores/tests/test_vistas_catalogo.py` (CP-1504 a CP-1517); los ajustes de CP-1460 y CP-1469 (D-844) |
| **Documentos de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) y [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_8.md](Pruebas_FRoja_Proveedores_8.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (14/11/2026). Sin migración. El autor agregó `openpyxl==3.1.5` a `requirements.txt` y, en `config/settings/base.py`, `MEDIA_ROOT` y la tarea `limpiar-catalogos-temporales` (a las 00:00). Detalle en IMPL-149. |

---

## 1. Ejecución

- En el proyecto: `pytest apps/proveedores`.
- La suite completa, en el proyecto, en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores (en el proyecto) | 284 | 2 | 0 |
| Suite completa, sin ventas | 2355 | 4 | 6 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3094** | **4** | **6** |

Las que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12, D-799) y CP-1148 y CP-1149 (el botón Pedidos). Respecto de la [fase verde 4](Pruebas_FVerde_Proveedores_4.md) (3039 pasan), suman las 55 ejecuciones del paso 4; los casos ajustados (CP-1460 y CP-1469) siguen pasando. Casos del paso que fallan: 0.

## 3. Resultado por caso de prueba (los del paso)

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1460 | `TestAltaDeProveedor::test_el_formulario_del_alta` | PASÓ | — |
| CP-1469 | `TestModificacionDeProveedor::test_el_formulario_con_los_datos_actuales` | PASÓ | — |
| CP-1485 | `TestLecturaDelCatalogo::test_lee_un_xlsx` | PASÓ | — |
| CP-1485 | `TestLecturaDelCatalogo::test_los_titulos_y_las_columnas` | PASÓ | — |
| CP-1485 | `TestLecturaDelCatalogo::test_el_nombre_es_opcional` | PASÓ | — |
| CP-1486 | `TestLecturaDelCatalogo::test_lee_un_csv[punto_y_coma_utf8]` | PASÓ | — |
| CP-1486 | `TestLecturaDelCatalogo::test_lee_un_csv[coma_utf8]` | PASÓ | — |
| CP-1486 | `TestLecturaDelCatalogo::test_lee_un_csv[punto_y_coma_windows]` | PASÓ | — |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista.xls]` | PASÓ | — |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista.docx]` | PASÓ | — |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista.txt]` | PASÓ | — |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista]` | PASÓ | — |
| CP-1487 | `TestLecturaDelCatalogo::test_la_extension_sin_distinguir_mayusculas` | PASÓ | — |
| CP-1488 | `TestLecturaDelCatalogo::test_mas_de_5_mb` | PASÓ | — |
| CP-1489 | `TestLecturaDelCatalogo::test_un_archivo_que_no_se_puede_leer[xlsx_danado]` | PASÓ | — |
| CP-1489 | `TestLecturaDelCatalogo::test_un_archivo_que_no_se_puede_leer[csv_ilegible]` | PASÓ | — |
| CP-1490 | `TestLecturaDelCatalogo::test_falta_una_columna[encabezados0-Falta la columna del c\xf3digo.]` | PASÓ | — |
| CP-1490 | `TestLecturaDelCatalogo::test_falta_una_columna[encabezados1-Falta la columna del nombre.]` | PASÓ | — |
| CP-1490 | `TestLecturaDelCatalogo::test_falta_una_columna[encabezados2-Falta la columna del precio.]` | PASÓ | — |
| CP-1490 | `TestLecturaDelCatalogo::test_sin_productos` | PASÓ | — |
| CP-1491 | `TestLecturaDelCatalogo::test_los_problemas_de_cada_fila` | PASÓ | — |
| CP-1492 | `TestLecturaDelCatalogo::test_un_codigo_repetido` | PASÓ | — |
| CP-1493 | `TestLecturaDelCatalogo::test_mas_de_diez_problemas` | PASÓ | — |
| CP-1494 | `TestProcesamientoDelCatalogo::test_el_primer_catalogo` | PASÓ | — |
| CP-1495 | `TestProcesamientoDelCatalogo::test_un_catalogo_nuevo` | PASÓ | — |
| CP-1496 | `TestProcesamientoDelCatalogo::test_el_mismo_archivo` | PASÓ | — |
| CP-1497 | `TestProcesamientoDelCatalogo::test_el_resumen_no_cambia_nada` | PASÓ | — |
| CP-1498 | `TestProcesamientoDelCatalogo::test_el_anuncio_de_la_actualizacion` | PASÓ | — |
| CP-1498 | `TestProcesamientoDelCatalogo::test_el_anuncio_en_singular_y_sin_lo_que_no_paso` | PASÓ | — |
| CP-1499 | `TestProcesamientoDelCatalogo::test_un_archivo_invalido_no_cambia_nada` | PASÓ | — |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_alta_con_el_catalogo` | PASÓ | — |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_alta_con_un_catalogo_invalido` | PASÓ | — |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_modificacion_con_el_catalogo` | PASÓ | — |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_modificacion_con_un_catalogo_invalido` | PASÓ | — |
| CP-1501 | `TestRendimiento::test_mil_articulos_en_menos_de_un_minuto` | PASÓ | — |
| CP-1502 | `TestLimpiezaDeTemporales::test_borra_los_temporales_de_mas_de_un_dia` | PASÓ | — |
| CP-1502 | `TestLimpiezaDeTemporales::test_sin_la_carpeta_no_falla` | PASÓ | — |
| CP-1503 | `TestLimpiezaDeTemporales::test_esta_programada_a_las_cero_horas` | PASÓ | — |
| CP-1504 | `TestElCampoDelCatalogo::test_el_campo_en_el_alta` | PASÓ | — |
| CP-1505 | `TestElCampoDelCatalogo::test_el_catalogo_actual_en_la_modificacion` | PASÓ | — |
| CP-1506 | `TestAltaConElCatalogo::test_aceptar_guarda_el_temporal_y_muestra_el_resumen` | PASÓ | — |
| CP-1507 | `TestAltaConElCatalogo::test_aceptar_la_confirmacion_registra_con_el_catalogo` | PASÓ | — |
| CP-1508 | `TestAltaConElCatalogo::test_un_catalogo_rechazado_en_el_alta[sin_la_columna_del_precio]` | PASÓ | — |
| CP-1508 | `TestAltaConElCatalogo::test_un_catalogo_rechazado_en_el_alta[formato]` | PASÓ | — |
| CP-1508 | `TestAltaConElCatalogo::test_un_catalogo_rechazado_en_el_alta[ilegible]` | PASÓ | — |
| CP-1509 | `TestAltaConElCatalogo::test_solo_un_archivo` | PASÓ | — |
| CP-1510 | `TestAltaConElCatalogo::test_otro_dato_invalido_con_un_catalogo_valido` | PASÓ | — |
| CP-1511 | `TestAltaConElCatalogo::test_cancelar_borra_el_temporal` | PASÓ | — |
| CP-1512 | `TestAltaConElCatalogo::test_una_referencia_alterada_vencida_o_sin_el_archivo` | PASÓ | — |
| CP-1512 | `TestAltaConElCatalogo::test_dentro_de_las_cinco_horas` | PASÓ | — |
| CP-1513 | `TestAltaConElCatalogo::test_falla_inesperada_no_registra_nada` | PASÓ | — |
| CP-1514 | `TestModificacionConElCatalogo::test_un_catalogo_nuevo` | PASÓ | — |
| CP-1515 | `TestModificacionConElCatalogo::test_el_mismo_catalogo` | PASÓ | — |
| CP-1516 | `TestModificacionConElCatalogo::test_sin_archivo_el_catalogo_no_cambia` | PASÓ | — |
| CP-1517 | `TestModificacionConElCatalogo::test_un_catalogo_rechazado_en_la_modificacion_se_avisa_al_gerente` | PASÓ | — |
| CP-1517 | `TestModificacionConElCatalogo::test_otro_formato_o_un_archivo_ilegible_en_la_modificacion[formato]` | PASÓ | — |
| CP-1517 | `TestModificacionConElCatalogo::test_otro_formato_o_un_archivo_ilegible_en_la_modificacion[ilegible]` | PASÓ | — |
