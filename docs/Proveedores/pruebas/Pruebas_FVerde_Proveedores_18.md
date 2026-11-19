# Pruebas — Fase verde 18 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: la edición manual del catálogo, el nombre obligatorio y la carga que actualiza solo el precio (D-968 a D-974) |
| **Pruebas** | CP-1769 a CP-1793 y los casos adaptados (ver la fase roja y D-974) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_24.md](Pruebas_FRoja_Proveedores_24.md) |
| **Implementación** | [IMPL-168](../implementaciones/IMPL-168_edicion_manual_del_catalogo.md) |
| **Cambios en el proyecto** | La implementación y la migración `proveedores/0007_nombre_obligatorio_del_catalogo`, aplicada en desarrollo con respaldo (`respaldos/gamagestion_antes_nombre_obligatorio_20261118.dump`), aprobadas por el autor (18/11/2026). Al implementar se adaptaron también CP-1495, CP-1721, la preparación de los casos del gráfico y CP-1570 y CP-1574 (sin su paso del nombre vacío, respuesta 473). |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2192 pasan, 5 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1292 pasan, 2 omitidas).

**3484 pasan, 0 fallan y 7 omitidas.** Pasan las 44 que fallaban en la fase roja; las omitidas son las de siempre. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios. La migración no encontró filas sin nombre en la base de desarrollo (2000 filas).

## 2. Las pruebas nuevas

| Archivo | Clase | Prueba | Resultado |
|---|---|---|---|
| `test_catalogo.py` | `TestElNombreObligatorio` | `test_una_fila_sin_nombre_rechaza_el_catalogo` | PASÓ |
| `test_catalogo.py` | `TestElNombreObligatorio` | `test_la_migracion_pone_sin_nombre` | PASÓ |
| `test_catalogo.py` | `TestLaCargaActualizaSoloElPrecio` | `test_un_catalogo_nuevo_actualiza_solo_el_precio` | PASÓ |
| `test_catalogo.py` | `TestLaCargaActualizaSoloElPrecio` | `test_se_vincula_con_el_nombre_guardado` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_modificar_dos_filas` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_el_codigo_en_minusculas_y_con_espacios` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_quitar_el_codigo_del_sistema` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_intercambiar_los_codigos_de_dos_filas` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[codigo_inexistente]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[codigo_de_un_fraccionado]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[codigo_dado_de_baja]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[codigo_de_otra_fila]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[nombre_vacio]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[nombre_largo]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[sin_precio]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[precio_negativo]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[tres_decimales]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_los_datos_que_no_se_aceptan[precio_mayor_al_maximo]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_el_catalogo_cambio[lo_mostrado_ya_no_es_lo_actual]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_el_catalogo_cambio[una_fila_que_no_es_del_catalogo]` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_sin_cambios` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_un_proveedor_dado_de_baja` | PASÓ |
| `test_catalogo.py` | `TestModificarElCatalogoAMano` | `test_lo_modificado_a_mano_y_un_catalogo_nuevo` | PASÓ |
| `test_tablas.py` | `TestCatalogoDePrecios` | `test_el_nombre_obligatorio` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElBotonModificarCatalogo` | `test_el_boton_con_el_permiso` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElBotonModificarCatalogo` | `test_sin_el_boton` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElBotonModificarCatalogo` | `test_el_servidor_controla_el_permiso` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElBotonModificarCatalogo` | `test_sin_sesion` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElBotonModificarCatalogo` | `test_dado_de_baja_o_inexistente` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElModoEdicion` | `test_el_modo_edicion` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestLaConfirmacionDelCatalogo` | `test_aceptar_pide_la_confirmacion` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestLaConfirmacionDelCatalogo` | `test_sin_cambios` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestLaConfirmacionDelCatalogo` | `test_cancelar_de_la_confirmacion_vuelve_con_lo_cargado` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestLosErroresDelCatalogo` | `test_errores_en_las_filas` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestLosErroresDelCatalogo` | `test_el_catalogo_cambio_mientras_se_editaba` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestLosErroresDelCatalogo` | `test_datos_alterados[fila_ajena]` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestLosErroresDelCatalogo` | `test_datos_alterados[listas_desparejas]` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElRegistroDelCatalogo` | `test_aceptar_registra_y_anuncia` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElRegistroDelCatalogo` | `test_falla_inesperada` | PASÓ |
| `test_vistas_ver_catalogo.py` | `TestElRecorridoDeLaEdicionManual` | `test_de_la_edicion_manual_al_grafico` | PASÓ |
| `test_catalogo.py` | `TestModificacionesSimultaneas` | `test_dos_modificaciones_del_mismo_catalogo` | PASÓ |
| `test_models.py` | `TestModificacionesSimultaneas` | `test_dos_modificaciones_al_mismo_nombre` | PASÓ |
