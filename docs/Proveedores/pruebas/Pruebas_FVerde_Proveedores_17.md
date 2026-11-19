# Pruebas — Fase verde 17 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: elegir las columnas del catálogo en la carga manual y las observaciones en la confirmación (D-963 a D-967) |
| **Pruebas** | CP-1751 a CP-1768; CP-1508 paso 1 y CP-1517 paso 1, adaptados |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_23.md](Pruebas_FRoja_Proveedores_23.md) |
| **Implementación** | [IMPL-167](../implementaciones/IMPL-167_columnas_del_catalogo.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (18/11/2026). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2192 pasan, 5 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1253 pasan, 2 omitidas).

**3445 pasan, 0 fallan y 7 omitidas.** Pasan las que fallaban en la fase roja y `test_catalogo.py` vuelve a cargarse; las omitidas son las de siempre. Los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Clase | Prueba | Resultado |
|---|---|---|---|
| `test_catalogo.py` | `TestLasColumnasElegidas` | `test_un_xlsx_con_las_columnas_elegidas` | PASÓ |
| `test_catalogo.py` | `TestLasColumnasElegidas` | `test_un_csv_con_las_columnas_elegidas` | PASÓ |
| `test_catalogo.py` | `TestLasColumnasElegidas` | `test_las_columnas_elegidas_mandan_sobre_los_titulos` | PASÓ |
| `test_catalogo.py` | `TestLasColumnasElegidas` | `test_los_problemas_de_las_filas` | PASÓ |
| `test_catalogo.py` | `TestLaMuestraDelCatalogo` | `test_la_muestra_del_archivo_de_ejemplo` | PASÓ |
| `test_catalogo.py` | `TestLaMuestraDelCatalogo` | `test_solo_las_tres_primeras_filas` | PASÓ |
| `test_catalogo.py` | `TestLaMuestraDelCatalogo` | `test_titulos_que_no_se_reconocen` | PASÓ |
| `test_vistas_catalogo.py` | `TestLaVentanaDeLasColumnas` | `test_la_ventana_en_el_alta` | PASÓ |
| `test_vistas_catalogo.py` | `TestLaVentanaDeLasColumnas` | `test_solo_las_tres_primeras_filas` | PASÓ |
| `test_vistas_catalogo.py` | `TestLaVentanaDeLasColumnas` | `test_la_ventana_en_la_modificacion` | PASÓ |
| `test_vistas_catalogo.py` | `TestLaVentanaDeLasColumnas` | `test_archivos_que_no_abren_la_ventana_en_el_alta[vacio]` | PASÓ |
| `test_vistas_catalogo.py` | `TestLaVentanaDeLasColumnas` | `test_archivos_que_no_abren_la_ventana_en_el_alta[dos_columnas]` | PASÓ |
| `test_vistas_catalogo.py` | `TestLaVentanaDeLasColumnas` | `test_un_archivo_de_dos_columnas_en_la_modificacion` | PASÓ |
| `test_vistas_catalogo.py` | `TestLosErroresDeLaVentana` | `test_columnas_sin_elegir_o_repetidas[sin_el_codigo]` | PASÓ |
| `test_vistas_catalogo.py` | `TestLosErroresDeLaVentana` | `test_columnas_sin_elegir_o_repetidas[sin_ninguna]` | PASÓ |
| `test_vistas_catalogo.py` | `TestLosErroresDeLaVentana` | `test_columnas_sin_elegir_o_repetidas[repetida]` | PASÓ |
| `test_vistas_catalogo.py` | `TestLosErroresDeLaVentana` | `test_un_numero_que_no_es_una_columna[9]` | PASÓ |
| `test_vistas_catalogo.py` | `TestLosErroresDeLaVentana` | `test_un_numero_que_no_es_una_columna[tres]` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_aceptar_en_el_alta` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_aceptar_en_la_modificacion` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_problemas_en_las_filas_en_el_alta` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_problemas_en_las_filas_en_la_modificacion` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_cancelar_en_el_alta` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_cancelar_en_la_modificacion` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_una_referencia_alterada_en_la_ventana` | PASÓ |
| `test_vistas_catalogo.py` | `TestAceptarYCancelarLaVentana` | `test_la_referencia_de_la_ventana_en_la_confirmacion` | PASÓ |
| `test_vistas_catalogo.py` | `TestLasObservacionesEnLaConfirmacion` | `test_con_observaciones_en_el_alta` | PASÓ |
| `test_vistas_catalogo.py` | `TestLasObservacionesEnLaConfirmacion` | `test_con_observaciones_en_la_modificacion` | PASÓ |
| `test_vistas_catalogo.py` | `TestLasObservacionesEnLaConfirmacion` | `test_sin_observaciones` | PASÓ |
| `test_vistas_catalogo.py` | `TestLasObservacionesEnLaConfirmacion` | `test_muchas_observaciones` | PASÓ |
| `test_vistas_catalogo.py` | `TestElRecorridoConLasColumnas` | `test_del_archivo_con_columnas_desconocidas_al_catalogo_cargado` | PASÓ |
