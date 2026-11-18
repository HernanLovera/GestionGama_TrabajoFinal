# Pruebas — Fase roja 2 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Nombres anteriores** | `Pruebas_FRoja_Inventario_2.md` (renombrado el 15/10/2026); `Pruebas_FVerde_Inventario_1.md` (hasta el 16/10/2026) |
| **Módulo** | Gestión de inventario (modelos) |
| **Pruebas** | `apps/inventario/tests/test_models.py` (CP-01 a CP-87) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_1.md](Pruebas_FRoja_Inventario_1.md) |
| **Cambio previo a esta ejecución** | Clases de clasificación renombradas según el MR: `Categoria`, `Marca`, `Modelo`, `Tamano` (IMPL-006) |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **222** (87 casos de prueba CP; algunos se ejecutan varias veces con distintos datos) |
| Pasaron (`.`) | **8** |
| Fallaron (`F`) | **61** |
| Con error en la preparación (`E`) | **153** |
| Código de salida de pytest | **1** (`TESTS_FAILED`: hubo pruebas fallidas o con error) |

**Códigos por prueba** (los que muestra pytest):

| Código | Significado |
|---|---|
| `.` | La prueba pasó. |
| `F` | La prueba se ejecutó y falló (el error ocurrió dentro de la prueba). |
| `E` | La prueba no llegó a ejecutarse: falló su preparación (una *fixture* de `conftest.py`). |

**Interpretación.** Es el resultado esperado de la fase roja. Ahora las pruebas se recolectan y se ejecutan, pero fallan porque el modelo todavía no tiene las operaciones del dominio que la documentación define (sección 4 del documento de pruebas):

- Las **153 con error de preparación** usan datos de `conftest.py` que se crean con `FormulaCalculo.vigente()`, que todavía no existe. Su fallo propio (el de la regla que verifican) recién podrá verse cuando exista esa operación.
- Las **61 fallidas** llaman directamente a operaciones que aún no existen: `FormulaCalculo.vigente()` y `crear()` de las clasificaciones.
- Las **8 que pasan** son las de estructura (CP-01 a CP-05): los atributos del MR ya se implementaron en IMPL-002.

---

## 2. Tipos de error

| Tipo de error | Mensaje | Casos |
|---|---|---|
| `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' | 169 |
| `AttributeError` | type object 'Categoria' has no attribute 'crear'. | 21 |
| `AttributeError` | type object 'Marca' has no attribute 'crear'. | 8 |
| `AttributeError` | type object 'Modelo' has no attribute 'crear'. | 8 |
| `AttributeError` | type object 'Tamano' has no attribute 'crear'. | 8 |

Todos los errores son `AttributeError`: se intenta usar una operación del dominio que la clase todavía no tiene. No hay fallos de valores (por ejemplo, un precio distinto del esperado) porque ninguna prueba llega aún a comprobar resultados.

---

## 3. Resultado por prueba

| CP | Título | Prueba (y datos del caso) | Código | Resultado | Dónde | Tipo de error | Mensaje |
|---|---|---|---|---|---|---|---|
| CP-01 | Atributos de Producto | `test_atributos_de_producto` | `.` | PASÓ | — | — | — |
| CP-02 | Atributos de ProductoEmpaquetado | `test_atributos_de_producto_empaquetado` | `.` | PASÓ | — | — | — |
| CP-03 | Atributos de ProductoFraccionado | `test_atributos_de_producto_fraccionado` | `.` | PASÓ | — | — | — |
| CP-04 | Atributos de las clasificaciones | `test_atributos_de_las_clasificaciones[Categoria]` | `.` | PASÓ | — | — | — |
| CP-04 | Atributos de las clasificaciones | `test_atributos_de_las_clasificaciones[Marca]` | `.` | PASÓ | — | — | — |
| CP-04 | Atributos de las clasificaciones | `test_atributos_de_las_clasificaciones[Modelo]` | `.` | PASÓ | — | — | — |
| CP-04 | Atributos de las clasificaciones | `test_atributos_de_las_clasificaciones[Tamano]` | `.` | PASÓ | — | — | — |
| CP-05 | Atributos de la fórmula de cálculo | `test_atributos_de_la_formula` | `.` | PASÓ | — | — | — |
| CP-06 | Fórmula vigente única | `test_vigente_devuelve_siempre_la_misma_formula` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-07 | Valores por defecto de la fórmula | `test_valores_por_defecto` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-08 | Cálculo del precio de venta | `test_aplicar_calcula_el_precio_de_venta[precio_compra0-esperado0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-08 | Cálculo del precio de venta | `test_aplicar_calcula_el_precio_de_venta[precio_compra1-esperado1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-08 | Cálculo del precio de venta | `test_aplicar_calcula_el_precio_de_venta[precio_compra2-esperado2]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-09 | Redondeo a dos decimales | `test_aplicar_redondea_a_dos_decimales` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-10 | Modificar la fórmula con valores válidos | `test_modificar_con_valores_validos[1-1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-10 | Modificar la fórmula con valores válidos | `test_modificar_con_valores_validos[99-1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-10 | Modificar la fórmula con valores válidos | `test_modificar_con_valores_validos[10-40]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-10 | Modificar la fórmula con valores válidos | `test_modificar_con_valores_validos[21-500]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-11 | Modificar la fórmula con valores inválidos | `test_modificar_con_valores_invalidos[0-50-iva]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-11 | Modificar la fórmula con valores inválidos | `test_modificar_con_valores_invalidos[100-50-iva]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-11 | Modificar la fórmula con valores inválidos | `test_modificar_con_valores_invalidos[10.5-50-iva]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-11 | Modificar la fórmula con valores inválidos | `test_modificar_con_valores_invalidos[21-0-ganancia]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-11 | Modificar la fórmula con valores inválidos | `test_modificar_con_valores_invalidos[21-7.5-ganancia]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-11 | Modificar la fórmula con valores inválidos | `test_modificar_con_valores_invalidos[None-50-iva]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-11 | Modificar la fórmula con valores inválidos | `test_modificar_con_valores_invalidos[21-None-ganancia]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-12 | Modificar la fórmula recalcula todos los precios | `test_modificar_recalcula_los_precios_de_todos_los_productos` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-13 | El recálculo omite productos con precio de compra 0 | `test_recalcular_precios_omite_productos_con_precio_de_compra_cero` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-14 | La base rechaza parámetros fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[iva-0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-14 | La base rechaza parámetros fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[iva-100]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-14 | La base rechaza parámetros fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[ganancia-0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Marca' has no attribute 'crear'. |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Modelo' has no attribute 'crear'. |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Tamano' has no attribute 'crear'. |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[categoria]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[marca]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[modelo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[tamano]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[categoria]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[marca]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[modelo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[tamano]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-23 | Alta de una categoría raíz | `test_crear_sin_padre_es_categoria_raiz` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-24 | Alta de una subcategoría | `test_crear_con_padre_es_subcategoria` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-25 | Profundidad máxima de subcategorías | `test_profundidad_maxima` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-26 | Subcategoría con el nombre de su padre | `test_subcategoria_no_puede_llamarse_como_su_padre[Herramientas]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-26 | Subcategoría con el nombre de su padre | `test_subcategoria_no_puede_llamarse_como_su_padre[herramientas]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-26 | Subcategoría con el nombre de su padre | `test_subcategoria_no_puede_llamarse_como_su_padre[HERRAMIENTAS]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-27 | Subcategoría con el nombre de otra raíz | `test_subcategoria_puede_llamarse_como_otra_categoria_raiz` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-28 | Subcategorías hermanas con el mismo nombre | `test_subcategorias_hermanas_no_repiten_nombre` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-29 | Subcategorías de padres distintos con el mismo nombre | `test_subcategorias_de_padres_distintos_pueden_repetir_nombre` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-30 | Categorías raíz con el mismo nombre | `test_categorias_raiz_no_repiten_nombre[Herramientas]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-30 | Categorías raíz con el mismo nombre | `test_categorias_raiz_no_repiten_nombre[herramientas]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-31 | Baja de una categoría con subcategorías | `test_dar_baja_con_subcategorias` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-32 | La base rechaza subcategorías hermanas repetidas | `test_la_base_rechaza_subcategorias_hermanas_repetidas` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'Categoria' has no attribute 'crear'. |
| CP-33 | Alta de un producto empaquetado | `test_alta_registra_los_datos_ingresados` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-34 | Precio de venta calculado en el alta | `test_alta_calcula_el_precio_de_venta` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-35 | Alta sin precio de compra | `test_alta_sin_precio_de_compra` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-36 | Con precio de compra 0 no se aplica la fórmula | `test_precio_de_compra_cero_no_usa_la_formula` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-37 | Valores por defecto de los datos opcionales | `test_valores_por_defecto_de_los_datos_opcionales` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[nombre]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[cod_producto]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[marca]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[modelo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[categoria]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[tamano]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[tipo_medicion]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-38 | Alta sin un dato obligatorio | `test_alta_sin_un_dato_obligatorio[cant_paquete]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR001-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[7791234567890-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[a1-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR 001-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[ TOR001-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR-001-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR001-F-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR#01-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR.01-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-40 | Código repetido | `test_codigo_repetido[CLV001]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-40 | Código repetido | `test_codigo_repetido[CLV001F]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-41 | Largo del nombre del producto | `test_largo_del_nombre` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-42 | Tipo de medición | `test_tipo_de_medicion[Unidades-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-42 | Tipo de medición | `test_tipo_de_medicion[Peso-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-42 | Tipo de medición | `test_tipo_de_medicion[Litros-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-42 | Tipo de medición | `test_tipo_de_medicion[-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Unidades-contenido0-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Unidades-contenido1-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Unidades-contenido2-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Unidades-contenido3-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Unidades-contenido4-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Peso-contenido5-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Peso-contenido6-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Peso-contenido7-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-43 | Contenido por paquete | `test_contenido_del_paquete[Peso-contenido8-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-44 | Cantidad de reposición | `test_cantidad_de_reposicion[1-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-44 | Cantidad de reposición | `test_cantidad_de_reposicion[50-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-44 | Cantidad de reposición | `test_cantidad_de_reposicion[0-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-44 | Cantidad de reposición | `test_cantidad_de_reposicion[-5-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-44 | Cantidad de reposición | `test_cantidad_de_reposicion[2.5-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-45 | Cantidad en stock del empaquetado | `test_cantidad_en_stock[Unidades-stock0-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-45 | Cantidad en stock del empaquetado | `test_cantidad_en_stock[Unidades-stock1-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-45 | Cantidad en stock del empaquetado | `test_cantidad_en_stock[Unidades-stock2-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-45 | Cantidad en stock del empaquetado | `test_cantidad_en_stock[Unidades-stock3-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-45 | Cantidad en stock del empaquetado | `test_cantidad_en_stock[Peso-stock4-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-45 | Cantidad en stock del empaquetado | `test_cantidad_en_stock[Peso-stock5-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-46 | Precio de compra | `test_precio_de_compra[precio0-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-46 | Precio de compra | `test_precio_de_compra[precio1-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-46 | Precio de compra | `test_precio_de_compra[precio2-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-46 | Precio de compra | `test_precio_de_compra[precio3-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-46 | Precio de compra | `test_precio_de_compra[precio4-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-46 | Precio de compra | `test_precio_de_compra[precio5-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-47 | Umbral mínimo | `test_umbral_minimo[0-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-47 | Umbral mínimo | `test_umbral_minimo[30-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-47 | Umbral mínimo | `test_umbral_minimo[-1-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-47 | Umbral mínimo | `test_umbral_minimo[2.5-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-48 | Estado de stock registrado en el alta | `test_alta_registra_el_estado_de_stock[stock0-10-Stock ideal]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-48 | Estado de stock registrado en el alta | `test_alta_registra_el_estado_de_stock[stock1-10-Stock bajo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-48 | Estado de stock registrado en el alta | `test_alta_registra_el_estado_de_stock[stock2-10-Sin stock]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-49 | Cálculo del estado de stock | `test_calcular_estado_stock[stock0-30-Stock ideal]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-49 | Cálculo del estado de stock | `test_calcular_estado_stock[stock1-30-Stock ideal]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-49 | Cálculo del estado de stock | `test_calcular_estado_stock[stock2-30-Stock bajo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-49 | Cálculo del estado de stock | `test_calcular_estado_stock[stock3-30-Stock bajo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-49 | Cálculo del estado de stock | `test_calcular_estado_stock[stock4-30-Sin stock]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-49 | Cálculo del estado de stock | `test_calcular_estado_stock[stock5-0-Sin stock]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-49 | Cálculo del estado de stock | `test_calcular_estado_stock[stock6-0-Stock ideal]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-50 | El paquete fraccionable crea su fraccionado | `test_paquete_fraccionable_crea_su_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-51 | Nombre y código del fraccionado | `test_nombre_y_codigo_del_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-52 | Datos heredados del paquete | `test_hereda_los_datos_del_paquete` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-53 | Estado inicial del fraccionado | `test_estado_inicial_del_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-54 | Precio del fraccionado | `test_precio_del_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-55 | Paquete no fraccionable | `test_paquete_no_fraccionable_no_crea_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-56 | Paquete fraccionable sin código de fraccionado | `test_fraccionable_sin_codigo_del_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-57 | Código del fraccionado repetido | `test_codigo_del_fraccionado_repetido` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-58 | Formato del código del fraccionado | `test_formato_del_codigo_del_fraccionado[CLV-001F]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-58 | Formato del código del fraccionado | `test_formato_del_codigo_del_fraccionado[CLV 001F]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-58 | Formato del código del fraccionado | `test_formato_del_codigo_del_fraccionado[CLV#1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-59 | Nombre del fraccionado de 100 caracteres | `test_nombre_compuesto_de_cien_caracteres` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-60 | La base impide dos fraccionados del mismo paquete | `test_la_base_rechaza_dos_fraccionados_del_mismo_paquete` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-61 | Modificar los datos permitidos | `test_modifica_los_datos_permitidos` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-62 | Recalcular el precio de venta al modificar | `test_recalcula_el_precio_de_venta` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-63 | Propagar los cambios al fraccionado | `test_propaga_los_cambios_al_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-64 | No alterar los datos propios del fraccionado | `test_no_altera_los_datos_propios_del_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-65 | Precio de compra a 0 | `test_precio_de_compra_a_cero` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-66 | Recalcular el estado de stock al modificar | `test_recalcula_el_estado_de_stock` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[cant_stock-valor0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[cant_stock-valor1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor2]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor3]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[nombre-]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[nombre-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-67 | Modificar con datos inválidos | `test_datos_invalidos_no_modifican_el_producto[marca-None]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-68 | Modificar el umbral mínimo | `test_modifica_el_umbral_y_recalcula_el_estado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-69 | Valores del umbral mínimo | `test_valores_del_umbral[0-True]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-69 | Valores del umbral mínimo | `test_valores_del_umbral[-1-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-69 | Valores del umbral mínimo | `test_valores_del_umbral[2.5-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-69 | Valores del umbral mínimo | `test_valores_del_umbral[None-False]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-70 | Unidades que resultan de fraccionar | `test_unidades_al_fraccionar` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-71 | Fraccionar un paquete no fraccionable | `test_un_paquete_no_fraccionable_no_se_puede_fraccionar` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-72 | Descontar paquetes del stock | `test_descontar_stock` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-73 | Descontar una cantidad inválida | `test_descontar_stock_invalido[0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-73 | Descontar una cantidad inválida | `test_descontar_stock_invalido[-1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-73 | Descontar una cantidad inválida | `test_descontar_stock_invalido[1.5]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-73 | Descontar una cantidad inválida | `test_descontar_stock_invalido[41]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-74 | Aumentar el stock del fraccionado | `test_aumentar_stock` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-75 | Aumentar el stock con valores inválidos | `test_aumentar_stock_valores[fraccionado-cantidad0-True]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-75 | Aumentar el stock con valores inválidos | `test_aumentar_stock_valores[fraccionado-cantidad1-False]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-75 | Aumentar el stock con valores inválidos | `test_aumentar_stock_valores[fraccionado-cantidad2-False]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-75 | Aumentar el stock con valores inválidos | `test_aumentar_stock_valores[fraccionado-cantidad3-False]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-75 | Aumentar el stock con valores inválidos | `test_aumentar_stock_valores[fraccionado_por_peso-cantidad4-True]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-75 | Aumentar el stock con valores inválidos | `test_aumentar_stock_valores[fraccionado_por_peso-cantidad5-False]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-76 | Modificar nombre y stock del fraccionado | `test_modifica_nombre_y_stock` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-77 | Modificar el fraccionado con datos inválidos | `test_datos_invalidos[-stock0-nombre]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-77 | Modificar el fraccionado con datos inválidos | `test_datos_invalidos[None-stock1-nombre]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-77 | Modificar el fraccionado con datos inválidos | `test_datos_invalidos[Clavos-stock2-cant_stock]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-78 | Precisión del stock del fraccionado | `test_precision_del_stock[fraccionado-stock0-True]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-78 | Precisión del stock del fraccionado | `test_precision_del_stock[fraccionado-stock1-False]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-78 | Precisión del stock del fraccionado | `test_precision_del_stock[fraccionado_por_peso-stock2-True]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-78 | Precisión del stock del fraccionado | `test_precision_del_stock[fraccionado_por_peso-stock3-False]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-79 | Sincronizar el fraccionado con su origen | `test_sincronizar_con_origen` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-80 | Estados posibles del fraccionado | `test_calcular_estado_stock[fraccionado-stock0-Sin stock]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-80 | Estados posibles del fraccionado | `test_calcular_estado_stock[fraccionado-stock1-Stock ideal]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-80 | Estados posibles del fraccionado | `test_calcular_estado_stock[fraccionado-stock2-Stock ideal]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-80 | Estados posibles del fraccionado | `test_calcular_estado_stock[fraccionado_por_peso-stock3-Stock ideal]` | `F` | FALLÓ | En la prueba | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-81 | Baja de un paquete con fraccionado | `test_baja_del_paquete_y_su_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-82 | Baja de un paquete sin fraccionado | `test_baja_de_un_paquete_sin_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-83 | Baja del fraccionado | `test_baja_del_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-84 | Guardar un dato inválido | `test_guardar_un_dato_invalido` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[cant_stock-valor0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[precio_compra-valor1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[cant_paquete-valor2]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[cant_reposicion-0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-86 | La base rechaza códigos repetidos | `test_la_base_rechaza_codigos_repetidos` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-87 | La base rechaza un producto sin tamaño | `test_la_base_rechaza_un_producto_sin_tamano` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |

---

## 4. Próximo paso

Implementar las operaciones del dominio del modelo de inventario (sección 4 del documento de pruebas), previa aprobación del autor. A medida que existan `FormulaCalculo.vigente()` y `crear()`, las pruebas con error de preparación pasarán a ejecutarse y mostrarán su fallo propio o pasarán.
