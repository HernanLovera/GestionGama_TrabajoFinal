# Pruebas — Fase roja 23 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: elegir las columnas del catálogo en la carga manual y las observaciones en la confirmación (D-963 a D-967) |
| **Pruebas** | CP-1751 a CP-1753, en `test_catalogo.py` (sección 19); CP-1754 a CP-1768, en `test_vistas_catalogo.py` (secciones 36 a 40); CP-1508 paso 1 y CP-1517 paso 1, adaptados |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_22.md](Pruebas_FRoja_Proveedores_22.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 431 a 449 y la corrección del título "Cód. proveedor", 18/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores --continue-on-collection-errors` (sin esa opción, el error al cargar `test_catalogo.py` corta la corrida entera).

## 2. Resumen

**23 fallan, 510 pasan y `test_catalogo.py` no se puede cargar.** Todo por lo que falta implementar:

| Pruebas | Por qué fallan |
|---|---|
| `test_catalogo.py` entero (CP-1751 a CP-1753 y las pruebas anteriores del archivo) | Importa `muestra_del_catalogo`, que no existe: el archivo no se carga y ninguna de sus pruebas corre. |
| CP-1754 a CP-1768 (23, en `test_vistas_catalogo.py`) | No existen la ventana de las columnas ni sus direcciones; la confirmación no muestra las observaciones; el archivo vacío y el de dos columnas se rechazan con los mensajes de las columnas que faltan. |
| CP-1508 paso 1 y CP-1517 paso 1 (adaptados) | Pasan: un precio negativo ya se rechaza hoy. |

CP-1766 (sin observaciones) también pasa: hoy la confirmación nunca las muestra.

## 3. Detalle

| Prueba | Por qué falla |
|---|---|
| `::apps.proveedores.tests.test_catalogo` | Lo que la prueba necesita de la ventana (sus datos ocultos o el formulario) todavía no existe. |
| `TestLaVentanaDeLasColumnas::test_la_ventana_en_el_alta` | No se abre la ventana de las columnas: el catálogo se rechaza por la columna que falta. |
| `TestLaVentanaDeLasColumnas::test_solo_las_tres_primeras_filas` | Lo que la prueba necesita de la ventana (sus datos ocultos o el formulario) todavía no existe. |
| `TestLaVentanaDeLasColumnas::test_la_ventana_en_la_modificacion` | No se abre la ventana de las columnas: el catálogo se rechaza por la columna que falta. |
| `TestLaVentanaDeLasColumnas::test_archivos_que_no_abren_la_ventana_en_el_alta[vacio]` | El catálogo se rechaza por las columnas que faltan, sin el mensaje nuevo ni la ventana. |
| `TestLaVentanaDeLasColumnas::test_archivos_que_no_abren_la_ventana_en_el_alta[dos_columnas]` | El catálogo se rechaza por las columnas que faltan, sin el mensaje nuevo ni la ventana. |
| `TestLaVentanaDeLasColumnas::test_un_archivo_de_dos_columnas_en_la_modificacion` | El catálogo se rechaza por las columnas que faltan, sin el mensaje nuevo ni la ventana. |
| `TestLosErroresDeLaVentana::test_columnas_sin_elegir_o_repetidas[sin_el_codigo]` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestLosErroresDeLaVentana::test_columnas_sin_elegir_o_repetidas[sin_ninguna]` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestLosErroresDeLaVentana::test_columnas_sin_elegir_o_repetidas[repetida]` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestLosErroresDeLaVentana::test_un_numero_que_no_es_una_columna[9]` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestLosErroresDeLaVentana::test_un_numero_que_no_es_una_columna[tres]` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestAceptarYCancelarLaVentana::test_aceptar_en_el_alta` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestAceptarYCancelarLaVentana::test_aceptar_en_la_modificacion` | No existe la dirección `proveedores:columnas_editar_proveedor`. |
| `TestAceptarYCancelarLaVentana::test_problemas_en_las_filas_en_el_alta` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestAceptarYCancelarLaVentana::test_problemas_en_las_filas_en_la_modificacion` | No existe la dirección `proveedores:columnas_editar_proveedor`. |
| `TestAceptarYCancelarLaVentana::test_cancelar_en_el_alta` | Lo que la prueba necesita de la ventana (sus datos ocultos o el formulario) todavía no existe. |
| `TestAceptarYCancelarLaVentana::test_cancelar_en_la_modificacion` | Lo que la prueba necesita de la ventana (sus datos ocultos o el formulario) todavía no existe. |
| `TestAceptarYCancelarLaVentana::test_una_referencia_alterada_en_la_ventana` | Lo que la prueba necesita de la ventana (sus datos ocultos o el formulario) todavía no existe. |
| `TestAceptarYCancelarLaVentana::test_la_referencia_de_la_ventana_en_la_confirmacion` | Lo que la prueba necesita de la ventana (sus datos ocultos o el formulario) todavía no existe. |
| `TestLasObservacionesEnLaConfirmacion::test_con_observaciones_en_el_alta` | No existe la dirección `proveedores:columnas_agregar_proveedor`. |
| `TestLasObservacionesEnLaConfirmacion::test_con_observaciones_en_la_modificacion` | La confirmación no muestra las observaciones. |
| `TestLasObservacionesEnLaConfirmacion::test_muchas_observaciones` | La confirmación no muestra las observaciones. |
| `TestElRecorridoConLasColumnas::test_del_archivo_con_columnas_desconocidas_al_catalogo_cargado` | No se abre la ventana de las columnas: el catálogo se rechaza por la columna que falta. |
