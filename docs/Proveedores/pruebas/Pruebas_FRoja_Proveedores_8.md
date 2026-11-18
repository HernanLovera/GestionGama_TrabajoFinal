# Pruebas — Fase roja 8 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 4, el catálogo de precios (D-825 a D-843) |
| **Pruebas** | `apps/proveedores/tests/test_catalogo.py` (CP-1485 a CP-1503) y `apps/proveedores/tests/test_vistas_catalogo.py` (CP-1504 a CP-1516) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_7.md](Pruebas_FRoja_Proveedores_7.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto, las piezas vacías: `apps/proveedores/catalogo.py` con `leer_catalogo` que devuelve una lista vacía; `apps/proveedores/tasks.py` con `limpiar_temporales` que no hace nada; en `Proveedor`, `resumen_catalogo` y `cargar_catalogo` que no hacen nada y devuelven None, y `crear` y `modificar` que aceptan `archivo` y `usuario` sin usarlos. Sin el campo en las ventanas, sin la referencia temporal, sin los avisos y sin la programación de la limpieza.

**Ejecución** (en la copia, con una base de prueba propia): `pytest apps/proveedores/tests/test_catalogo.py apps/proveedores/tests/test_vistas_catalogo.py --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **52** (32 CP) |
| Fallaron | **49** |
| Pasaron | **3** |

**Las 49 que fallan** lo hacen por lo que falta: la lectura no devuelve los productos ni rechaza nada, el procesamiento no guarda el catálogo ni el archivo ni anuncia, el alta y la modificación ignoran el archivo, la ventana no tiene el campo ni guarda el temporal, no se avisa al gerente, la limpieza no borra y no está programada. Ninguna falla por un error de las pruebas.

**Las 3 que pasan, y por qué está bien:** son de &quot;no ocurre&quot;. CP-1502 paso 3 (la limpieza sin la carpeta no falla): la tarea vacía no hace nada. CP-1510 y CP-1511: no queda un temporal porque nunca se guarda. Se cubren en la mutación.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1485 | `TestLecturaDelCatalogo::test_el_nombre_es_opcional` | FALLÓ | `AssertionError: assert [] == [('TOR001', '...al('950.00'))]` |
| CP-1485 | `TestLecturaDelCatalogo::test_lee_un_xlsx` | FALLÓ | `AssertionError: assert [] == [('TOR001', '...l('8200.00'))]` |
| CP-1485 | `TestLecturaDelCatalogo::test_los_titulos_y_las_columnas` | FALLÓ | `AssertionError: assert [] == [('TOR001', '...al('950.00'))]` |
| CP-1486 | `TestLecturaDelCatalogo::test_lee_un_csv[coma_utf8]` | FALLÓ | `AssertionError: assert [] == [('TOR001', '...l('1234.56'))]` |
| CP-1486 | `TestLecturaDelCatalogo::test_lee_un_csv[punto_y_coma_utf8]` | FALLÓ | `AssertionError: assert [] == [('TOR001', '...l('1234.56'))]` |
| CP-1486 | `TestLecturaDelCatalogo::test_lee_un_csv[punto_y_coma_windows]` | FALLÓ | `AssertionError: assert [] == [('TOR001', '...l('1234.56'))]` |
| CP-1487 | `TestLecturaDelCatalogo::test_la_extension_sin_distinguir_mayusculas` | FALLÓ | `AssertionError: assert 0 == 3` |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista.docx]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista.txt]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista.xls]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1487 | `TestLecturaDelCatalogo::test_otro_formato[lista]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1488 | `TestLecturaDelCatalogo::test_mas_de_5_mb` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1489 | `TestLecturaDelCatalogo::test_un_archivo_que_no_se_puede_leer[csv_ilegible]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1489 | `TestLecturaDelCatalogo::test_un_archivo_que_no_se_puede_leer[xlsx_danado]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1490 | `TestLecturaDelCatalogo::test_falta_una_columna[encabezados0-Falta la columna del c\xf3digo.]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1490 | `TestLecturaDelCatalogo::test_falta_una_columna[encabezados1-Falta la columna del nombre.]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1490 | `TestLecturaDelCatalogo::test_falta_una_columna[encabezados2-Falta la columna del precio.]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1490 | `TestLecturaDelCatalogo::test_sin_productos` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1491 | `TestLecturaDelCatalogo::test_los_problemas_de_cada_fila` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1492 | `TestLecturaDelCatalogo::test_un_codigo_repetido` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1493 | `TestLecturaDelCatalogo::test_mas_de_diez_problemas` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1494 | `TestProcesamientoDelCatalogo::test_el_primer_catalogo` | FALLÓ | `AssertionError: assert None == {'TOR001': ('Caja de tornillos 6x40', Decimal('950.00')), 'TOR002': ('Caja de tornillos 8x60', Decimal('1200.50')), 'CEM001': ('B` |
| CP-1495 | `TestProcesamientoDelCatalogo::test_un_catalogo_nuevo` | FALLÓ | `AssertionError: assert None == {'TOR001': ('Caja de tornillos 6x40', Decimal('990.00')), 'CEM001': ('Bolsa de cemento portland 25 kg', Decimal('8200.... 'TOR003` |
| CP-1496 | `TestProcesamientoDelCatalogo::test_el_mismo_archivo` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1497 | `TestProcesamientoDelCatalogo::test_el_resumen_no_cambia_nada` | FALLÓ | `AssertionError: assert None == {'total': 2, 'nuevos': ['TOR009'], 'cambiados': ['TOR001'], 'quitados': ['CEM001', 'TOR002'], ...}` |
| CP-1498 | `TestProcesamientoDelCatalogo::test_el_anuncio_de_la_actualizacion` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...': True, ...}]` |
| CP-1498 | `TestProcesamientoDelCatalogo::test_el_anuncio_en_singular_y_sin_lo_que_no_paso` | FALLÓ | `IndexError: list index out of range` |
| CP-1499 | `TestProcesamientoDelCatalogo::test_un_archivo_invalido_no_cambia_nada` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_alta_con_el_catalogo` | FALLÓ | `TypeError: 'NoneType' object is not iterable` |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_alta_con_un_catalogo_invalido` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_modificacion_con_el_catalogo` | FALLÓ | `AssertionError: assert None == {'TOR009': ('Nuevo', Decimal('10.00'))}` |
| CP-1500 | `TestAltaYModificacionConElCatalogo::test_modificacion_con_un_catalogo_invalido` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1501 | `TestRendimiento::test_mil_articulos_en_menos_de_un_minuto` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1502 | `TestLimpiezaDeTemporales::test_borra_los_temporales_de_mas_de_un_dia` | FALLÓ | `AssertionError: assert not True` |
| CP-1502 | `TestLimpiezaDeTemporales::test_sin_la_carpeta_no_falla` | PASÓ | — |
| CP-1503 | `TestLimpiezaDeTemporales::test_esta_programada_a_las_cero_horas` | FALLÓ | `assert 0 == 1` |
| CP-1504 | `TestElCampoDelCatalogo::test_el_campo_en_el_alta` | FALLÓ | `AssertionError: assert 'catálogo del proveedor (opcional)' in ' agregar proveedor nombre: correo electrónico: dirección (opcional): teléfono (opcional): aceptar` |
| CP-1505 | `TestElCampoDelCatalogo::test_el_catalogo_actual_en_la_modificacion` | FALLÓ | `AssertionError: assert 'catálogo del proveedor (opcional)' in ' modificar proveedor nombre: dirección (opcional): teléfono (opcional): aceptar cancelar '` |
| CP-1506 | `TestAltaConElCatalogo::test_aceptar_guarda_el_temporal_y_muestra_el_resumen` | FALLÓ | `AssertionError: assert 'catálogo lista_perez.xlsx: 3 productos (3 nuevos).' in ' ¿está seguro de que quiere dar de alta al proveedor distribuidora pérez s.r.l. ` |
| CP-1507 | `TestAltaConElCatalogo::test_aceptar_la_confirmacion_registra_con_el_catalogo` | FALLÓ | `AssertionError: assert None == ['CEM001', 'TOR001', 'TOR002']` |
| CP-1508 | `TestAltaConElCatalogo::test_otro_formato_o_un_archivo_ilegible[formato]` | FALLÓ | `KeyError: 'form'` |
| CP-1508 | `TestAltaConElCatalogo::test_otro_formato_o_un_archivo_ilegible[ilegible]` | FALLÓ | `KeyError: 'form'` |
| CP-1508 | `TestAltaConElCatalogo::test_un_catalogo_invalido_se_informa_y_se_avisa_al_gerente` | FALLÓ | `KeyError: 'form'` |
| CP-1509 | `TestAltaConElCatalogo::test_solo_un_archivo` | FALLÓ | `KeyError: 'form'` |
| CP-1510 | `TestAltaConElCatalogo::test_otro_dato_invalido_con_un_catalogo_valido` | PASÓ | — |
| CP-1511 | `TestAltaConElCatalogo::test_cancelar_borra_el_temporal` | PASÓ | — |
| CP-1512 | `TestAltaConElCatalogo::test_dentro_de_las_cinco_horas` | FALLÓ | `AssertionError: assert None == ['CEM001', 'TOR001', 'TOR002']` |
| CP-1512 | `TestAltaConElCatalogo::test_una_referencia_alterada_vencida_o_sin_el_archivo` | FALLÓ | `KeyError: 'catalogo_temporal'` |
| CP-1513 | `TestAltaConElCatalogo::test_falla_inesperada_no_registra_nada` | FALLÓ | `assert not True` |
| CP-1514 | `TestModificacionConElCatalogo::test_un_catalogo_nuevo` | FALLÓ | `assert 'catálogo lista_diciembre.xlsx: 4 productos (2 nuevos, 1 con el precio cambiado, 1 que ya no está).' in ' ¿está seguro de que quiere modificar al proveed` |
| CP-1515 | `TestModificacionConElCatalogo::test_el_mismo_catalogo` | FALLÓ | `assert 'catálogo otra_copia.xlsx: no tiene cambios.' in ' ¿está seguro de que quiere modificar al proveedor distribuidora pérez s.r.l. (ventas@perez.com.ar)? ac` |
| CP-1516 | `TestModificacionConElCatalogo::test_sin_archivo_el_catalogo_no_cambia` | FALLÓ | `AssertionError: assert None == ['CEM001', 'TOR001', 'TOR002']` |
