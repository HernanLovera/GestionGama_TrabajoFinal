# Pruebas — Fase roja 24 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: la edición manual del catálogo, el nombre obligatorio y la carga que actualiza solo el precio (D-968 a D-974) |
| **Pruebas** | CP-1769 a CP-1781 (`test_catalogo.py`, sección 20, y CP-1770 en `test_tablas.py`); CP-1782 a CP-1793 (`test_vistas_ver_catalogo.py`, secciones 41 a 46); los adaptados CP-1485 paso 3, CP-1432 pasos 8 y 9, CP-1518, CP-1713 y CP-1538 |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_23.md](Pruebas_FRoja_Proveedores_23.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 451 a 472, 18/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores`.

## 2. Resumen

**44 fallan y 590 pasan.** Las que pasan son las demás del módulo; las que fallan, todas por lo que falta implementar: el método `modificar_filas`, las direcciones de la edición manual y el botón, el nombre obligatorio (lectura, modelo, base y migración) y la carga que todavía actualiza el nombre.

## 3. Detalle

| Prueba | Por qué falla |
|---|---|
| `TestLecturaDelCatalogo::test_una_fila_sin_nombre` | El nombre todavía no es obligatorio: la fila, el item o la base lo aceptan vacío. |
| `TestProcesamientoDelCatalogo::test_solo_cambian_nombres` | La carga todavía actualiza el nombre de las filas que ya estaban. |
| `TestLaCargaConElCodigoDelProveedor::test_un_catalogo_nuevo_se_compara_por_el_codigo_del_proveedor` | La carga todavía actualiza el nombre de las filas que ya estaban. |
| `TestElNombreObligatorio::test_una_fila_sin_nombre_rechaza_el_catalogo` | El nombre todavía no es obligatorio: la fila, el item o la base lo aceptan vacío. |
| `TestElNombreObligatorio::test_la_migracion_pone_sin_nombre` | No existe la migración del nombre obligatorio. |
| `TestLaCargaActualizaSoloElPrecio::test_un_catalogo_nuevo_actualiza_solo_el_precio` | La carga todavía actualiza el nombre de las filas que ya estaban. |
| `TestLaCargaActualizaSoloElPrecio::test_se_vincula_con_el_nombre_guardado` | La carga todavía actualiza el nombre de las filas que ya estaban. |
| `TestModificarElCatalogoAMano::test_modificar_dos_filas` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_el_codigo_en_minusculas_y_con_espacios` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_quitar_el_codigo_del_sistema` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_intercambiar_los_codigos_de_dos_filas` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[codigo_inexistente]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[codigo_de_un_fraccionado]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[codigo_dado_de_baja]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[codigo_de_otra_fila]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[nombre_vacio]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[nombre_largo]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[sin_precio]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[precio_negativo]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[tres_decimales]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_los_datos_que_no_se_aceptan[precio_mayor_al_maximo]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_el_catalogo_cambio[lo_mostrado_ya_no_es_lo_actual]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_el_catalogo_cambio[una_fila_que_no_es_del_catalogo]` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_sin_cambios` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_un_proveedor_dado_de_baja` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestModificarElCatalogoAMano::test_lo_modificado_a_mano_y_un_catalogo_nuevo` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
| `TestCatalogoDePrecios::test_item_largos_maximos_y_sin_nombre` | El nombre todavía no es obligatorio: la fila, el item o la base lo aceptan vacío. |
| `TestCatalogoDePrecios::test_el_nombre_obligatorio` | El nombre todavía no es obligatorio: la fila, el item o la base lo aceptan vacío. |
| `TestElBotonModificarCatalogo::test_el_boton_con_el_permiso` | La ventana del catálogo no tiene el botón de la edición manual. |
| `TestElBotonModificarCatalogo::test_el_servidor_controla_el_permiso` | No existe la dirección `proveedores:editar_catalogo`. |
| `TestElBotonModificarCatalogo::test_sin_sesion` | No existe la dirección `proveedores:editar_catalogo`. |
| `TestElBotonModificarCatalogo::test_dado_de_baja_o_inexistente` | No existe la dirección `proveedores:editar_catalogo`. |
| `TestElModoEdicion::test_el_modo_edicion` | No existe la dirección `proveedores:editar_catalogo`. |
| `TestLaConfirmacionDelCatalogo::test_aceptar_pide_la_confirmacion` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestLaConfirmacionDelCatalogo::test_sin_cambios` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestLaConfirmacionDelCatalogo::test_cancelar_de_la_confirmacion_vuelve_con_lo_cargado` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestLosErroresDelCatalogo::test_errores_en_las_filas` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestLosErroresDelCatalogo::test_el_catalogo_cambio_mientras_se_editaba` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestLosErroresDelCatalogo::test_datos_alterados[fila_ajena]` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestLosErroresDelCatalogo::test_datos_alterados[listas_desparejas]` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestElRegistroDelCatalogo::test_aceptar_registra_y_anuncia` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestElRegistroDelCatalogo::test_falla_inesperada` | No existe la dirección `proveedores:confirmar_catalogo`. |
| `TestElRecorridoDeLaEdicionManual::test_de_la_edicion_manual_al_grafico` | No existe la dirección `proveedores:editar_catalogo`. |
| `TestModificacionesSimultaneas::test_dos_modificaciones_del_mismo_catalogo` | `CatalogoPrecios` no tiene el método `modificar_filas`. |
