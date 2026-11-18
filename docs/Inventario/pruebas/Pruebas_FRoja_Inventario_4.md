# Pruebas — Fase roja 4 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Nombres anteriores** | `Pruebas_FRoja_Inventario_4.md` (renombrado el 15/10/2026); `Pruebas_FVerde_Inventario_3.md` (hasta el 16/10/2026) |
| **Módulo** | Gestión de inventario (modelos) |
| **Pruebas** | `apps/inventario/tests/test_models.py` (CP-01 a CP-112) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_3.md](Pruebas_FRoja_Inventario_3.md) |
| **Cambio previo a esta ejecución** | Se agregaron las pruebas con dependencias de otros módulos (CP-88 a CP-112, con simuladores y pruebas de integración omitidas), se modificaron CP-13, CP-22, CP-36, CP-72, CP-81, CP-82 y CP-83, y el documento de pruebas pasó a 112 casos (D-39 a D-52, IMPL-008). El código de la aplicación no cambió. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **258** (112 casos de prueba CP; algunos se ejecutan varias veces con distintos datos) |
| Pasaron (`.`) | **29** |
| Fallaron (`F`) | **44** |
| Con error en la preparación (`E`) | **178** |
| Omitidas (`s`) | **7** |
| Código de salida de pytest | **1 (`TESTS_FAILED`: hubo pruebas fallidas o con error)** |

**Por caso de prueba (CP):**

| Situación | CP |
|---|---|
| Algún caso con error de preparación | 78 |
| Pasan todos sus casos | 15 |
| Algún caso falla | 12 |
| Omitidos (integración pendiente) | 7 |

**Códigos por prueba** (los que muestra pytest):

| Código | Significado |
|---|---|
| `.` | La prueba pasó. |
| `F` | La prueba se ejecutó y falló (el error ocurrió dentro de la prueba). |
| `E` | La prueba no llegó a ejecutarse: falló su preparación (una *fixture* de `conftest.py`). |
| `s` | La prueba está marcada como omitida (integración con un módulo todavía no implementado). |

**Interpretación.** Sigue siendo la fase roja esperada. Respecto de la fase roja 3:

- **Los 29 casos que pasaban siguen pasando.** Son los de estructura, clasificaciones y jerarquía de categorías que ya cumple el modelo.
- **Las 7 pruebas de integración (CP-106 a CP-112) quedan omitidas**, como se decidió (D-52), hasta que existan los módulos de pedidos, proveedores, reservas y descuentos.
- **La mayoría de las pruebas nuevas da error de preparación**, porque sus datos dependen de `FormulaCalculo.vigente()`, que todavía no existe. Recién cuando exista se va a ver su fallo propio. Se espera que ese fallo sea que las funciones de contacto con otros módulos no existen en inventario (`apps.inventario.models.<función>`), es decir, que el simulador no tiene qué reemplazar.
- **Los fallos con causa propia son los mismos que en la fase roja 3**: falta `vigente()`, falta `dar_baja()` en las clasificaciones (ahora también en CP-95) y el error de nombre repetido no indica el campo (CP-17, CP-28, CP-30).

---

## 2. Tipos de error

| Tipo de error | Mensaje | Casos |
|---|---|---|
| `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' | 194 |
| `AssertionError` | assert 'nombre' in {'__all__'} | 15 |
| `AttributeError` | 'Categoria' object has no attribute 'dar_baja' | 4 |
| `AttributeError` | 'Marca' object has no attribute 'dar_baja' | 3 |
| `AttributeError` | 'Modelo' object has no attribute 'dar_baja' | 3 |
| `AttributeError` | 'Tamano' object has no attribute 'dar_baja' | 3 |

`AttributeError`: la prueba usa una operación que la clase todavía no tiene. `AssertionError`: la operación existe, pero el resultado no es el esperado (acá, el campo señalado en el error). Las pruebas omitidas no tienen tipo de error.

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
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Categoria]` | `.` | PASÓ | — | — | — |
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Marca]` | `.` | PASÓ | — | — | — |
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Modelo]` | `.` | PASÓ | — | — | — |
| CP-15 | Alta de una clasificación | `test_crear_registra_la_clasificacion_activa[Tamano]` | `.` | PASÓ | — | — | — |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Categoria]` | `.` | PASÓ | — | — | — |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Marca]` | `.` | PASÓ | — | — | — |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Modelo]` | `.` | PASÓ | — | — | — |
| CP-16 | Largo del nombre de una clasificación | `test_largo_del_nombre[Tamano]` | `.` | PASÓ | — | — | — |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Categoria]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Marca]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Modelo]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[Pinturas-Tamano]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Categoria]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Marca]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Modelo]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[pinturas-Tamano]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Categoria]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Marca]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Modelo]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-17 | Nombre repetido entre clasificaciones activas | `test_nombre_repetido_entre_activas[PINTURAS-Tamano]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Categoria' object has no attribute 'dar_baja' |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Marca' object has no attribute 'dar_baja' |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Modelo' object has no attribute 'dar_baja' |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `test_nombre_dado_de_baja_puede_reutilizarse[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Tamano' object has no attribute 'dar_baja' |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Categoria]` | `.` | PASÓ | — | — | — |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Marca]` | `.` | PASÓ | — | — | — |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Modelo]` | `.` | PASÓ | — | — | — |
| CP-19 | La base rechaza nombres repetidos entre activas | `test_la_base_rechaza_nombres_repetidos_entre_activas[Tamano]` | `.` | PASÓ | — | — | — |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Categoria' object has no attribute 'dar_baja' |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Marca' object has no attribute 'dar_baja' |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Modelo' object has no attribute 'dar_baja' |
| CP-20 | Baja de una clasificación sin productos | `test_dar_baja_sin_productos_asignados[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Tamano' object has no attribute 'dar_baja' |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[categoria]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[marca]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[modelo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-21 | Baja de una clasificación con un producto activo | `test_dar_baja_con_un_producto_activo_asignado[tamano]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[categoria]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[marca]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[modelo]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-22 | Los productos dados de baja no cuentan como asignados | `test_productos_dados_de_baja_no_cuentan_como_asignados[tamano]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-23 | Alta de una categoría raíz | `test_crear_sin_padre_es_categoria_raiz` | `.` | PASÓ | — | — | — |
| CP-24 | Alta de una subcategoría | `test_crear_con_padre_es_subcategoria` | `.` | PASÓ | — | — | — |
| CP-25 | Profundidad máxima de subcategorías | `test_profundidad_maxima` | `.` | PASÓ | — | — | — |
| CP-26 | Subcategoría con el nombre de su padre | `test_subcategoria_no_puede_llamarse_como_su_padre[Herramientas]` | `.` | PASÓ | — | — | — |
| CP-26 | Subcategoría con el nombre de su padre | `test_subcategoria_no_puede_llamarse_como_su_padre[herramientas]` | `.` | PASÓ | — | — | — |
| CP-26 | Subcategoría con el nombre de su padre | `test_subcategoria_no_puede_llamarse_como_su_padre[HERRAMIENTAS]` | `.` | PASÓ | — | — | — |
| CP-27 | Subcategoría con el nombre de otra raíz | `test_subcategoria_puede_llamarse_como_otra_categoria_raiz` | `.` | PASÓ | — | — | — |
| CP-28 | Subcategorías hermanas con el mismo nombre | `test_subcategorias_hermanas_no_repiten_nombre` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-29 | Subcategorías de padres distintos con el mismo nombre | `test_subcategorias_de_padres_distintos_pueden_repetir_nombre` | `.` | PASÓ | — | — | — |
| CP-30 | Categorías raíz con el mismo nombre | `test_categorias_raiz_no_repiten_nombre[Herramientas]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-30 | Categorías raíz con el mismo nombre | `test_categorias_raiz_no_repiten_nombre[herramientas]` | `F` | FALLÓ | En la prueba | `AssertionError` | assert 'nombre' in {'__all__'} |
| CP-31 | Baja de una categoría con subcategorías | `test_dar_baja_con_subcategorias` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Categoria' object has no attribute 'dar_baja' |
| CP-32 | La base rechaza subcategorías hermanas repetidas | `test_la_base_rechaza_subcategorias_hermanas_repetidas` | `.` | PASÓ | — | — | — |
| CP-33 | Alta de un producto empaquetado | `test_alta_registra_los_datos_ingresados` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-34 | Precio de venta calculado en el alta | `test_alta_calcula_el_precio_de_venta` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-35 | Alta sin precio de compra | `test_alta_sin_precio_de_compra` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-36 | Con precio de compra 0 el precio de venta es 0 | `test_precio_de_compra_cero_da_precio_de_venta_cero` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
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
| CP-83 | El fraccionado no se da de baja por separado | `test_el_fraccionado_no_se_da_de_baja_por_separado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-84 | Guardar un dato inválido | `test_guardar_un_dato_invalido` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[cant_stock-valor0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[precio_compra-valor1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[cant_paquete-valor2]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-85 | La base rechaza valores fuera de rango | `test_la_base_rechaza_valores_fuera_de_rango[cant_reposicion-0]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-86 | La base rechaza códigos repetidos | `test_la_base_rechaza_codigos_repetidos` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-87 | La base rechaza un producto sin tamaño | `test_la_base_rechaza_un_producto_sin_tamano` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-88 | Baja rechazada por un pedido pendiente | `test_baja_rechazada_por_pedido_pendiente` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-89 | Baja rechazada por una consulta de disponibilidad pendiente | `test_baja_rechazada_por_consulta_pendiente` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-90 | Baja rechazada por una reserva pendiente del paquete | `test_baja_rechazada_por_reserva_pendiente_del_paquete` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-91 | Baja rechazada por una reserva pendiente del fraccionado | `test_baja_rechazada_por_reserva_pendiente_del_fraccionado` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-92 | Baja correcta: consultas y aviso a descuentos | `test_baja_correcta_consulta_y_avisa_a_descuentos` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-93 | Falla de un módulo durante la baja | `test_falla_de_un_modulo_durante_la_baja[pedidos]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-93 | Falla de un módulo durante la baja | `test_falla_de_un_modulo_durante_la_baja[consultas]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-93 | Falla de un módulo durante la baja | `test_falla_de_un_modulo_durante_la_baja[reservas]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-93 | Falla de un módulo durante la baja | `test_falla_de_un_modulo_durante_la_baja[descuentos]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-94 | Baja de un producto ya dado de baja | `test_baja_de_un_producto_ya_dado_de_baja` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-95 | Baja de una clasificación ya dada de baja | `test_baja_de_una_clasificacion_ya_dada_de_baja[Categoria]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Categoria' object has no attribute 'dar_baja' |
| CP-95 | Baja de una clasificación ya dada de baja | `test_baja_de_una_clasificacion_ya_dada_de_baja[Marca]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Marca' object has no attribute 'dar_baja' |
| CP-95 | Baja de una clasificación ya dada de baja | `test_baja_de_una_clasificacion_ya_dada_de_baja[Modelo]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Modelo' object has no attribute 'dar_baja' |
| CP-95 | Baja de una clasificación ya dada de baja | `test_baja_de_una_clasificacion_ya_dada_de_baja[Tamano]` | `F` | FALLÓ | En la prueba | `AttributeError` | 'Tamano' object has no attribute 'dar_baja' |
| CP-96 | Fraccionar dejando el paquete bajo el umbral inicia la reposición | `test_fraccionar_bajo_el_umbral_inicia_la_reposicion` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-97 | Fraccionar sin quedar bajo el umbral no inicia la reposición | `test_fraccionar_sin_quedar_bajo_el_umbral_no_la_inicia[30]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-97 | Fraccionar sin quedar bajo el umbral no inicia la reposición | `test_fraccionar_sin_quedar_bajo_el_umbral_no_la_inicia[1]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-98 | Cambios hechos por el usuario no inician la reposición | `test_cambios_hechos_por_el_usuario_no_la_inician[modificar_umbral]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-98 | Cambios hechos por el usuario no inician la reposición | `test_cambios_hechos_por_el_usuario_no_la_inician[modificar_stock]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-99 | Falla de la reposición al fraccionar | `test_falla_de_la_reposicion_al_fraccionar` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-100 | El alta de un producto expirable solicita su descuento por expiración | `test_alta_de_un_producto_expirable_solicita_su_descuento[descuento creado]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-100 | El alta de un producto expirable solicita su descuento por expiración | `test_alta_de_un_producto_expirable_solicita_su_descuento[None]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-101 | El alta de un producto no expirable no solicita descuento | `test_alta_de_un_producto_no_expirable` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-102 | Falla del módulo de descuentos en el alta | `test_falla_del_modulo_de_descuentos_en_el_alta` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-103 | Un aumento de stock de un producto expirable solicita cargar lotes | `test_aumento_de_stock_solicita_cargar_lotes[paquete]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-103 | Un aumento de stock de un producto expirable solicita cargar lotes | `test_aumento_de_stock_solicita_cargar_lotes[fraccionado]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-104 | Sin aumento de stock o producto no expirable: no se solicitan lotes | `test_sin_aumento_o_no_expirable_no_solicita_lotes[disminucion]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-104 | Sin aumento de stock o producto no expirable: no se solicitan lotes | `test_sin_aumento_o_no_expirable_no_solicita_lotes[no_expirable]` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-105 | Falla al solicitar la carga de lotes | `test_falla_al_solicitar_la_carga_de_lotes` | `E` | ERROR (preparación) | En la preparación (fixture) | `AttributeError` | type object 'FormulaCalculo' has no attribute 'vigente' |
| CP-106 | Integración: baja con un pedido pendiente real | `test_baja_con_pedido_pendiente` | `s` | OMITIDA | No se ejecuta | — | Pendiente: módulo de pedidos no implementado (DEP-01). |
| CP-107 | Integración: baja con una consulta pendiente real | `test_baja_con_consulta_pendiente` | `s` | OMITIDA | No se ejecuta | — | Pendiente: módulo de proveedores no implementado (DEP-02). |
| CP-108 | Integración: baja con una reserva pendiente real | `test_baja_con_reserva_pendiente` | `s` | OMITIDA | No se ejecuta | — | Pendiente: reservas (módulo de ventas) no implementadas (DEP-03). |
| CP-109 | Integración: la baja quita el producto de sus descuentos | `test_baja_quita_el_producto_de_sus_descuentos` | `s` | OMITIDA | No se ejecuta | — | Pendiente: módulo de descuentos no implementado (DEP-04). |
| CP-110 | Integración: fraccionar bajo el umbral crea una consulta automática | `test_fraccionar_bajo_el_umbral_inicia_una_consulta` | `s` | OMITIDA | No se ejecuta | — | Pendiente: módulo de proveedores no implementado (DEP-05). |
| CP-111 | Integración: el alta de un expirable crea su descuento | `test_alta_de_un_expirable_crea_su_descuento` | `s` | OMITIDA | No se ejecuta | — | Pendiente: módulo de descuentos no implementado (DEP-07a). |
| CP-112 | Integración: un aumento de stock pide cargar lotes | `test_aumento_de_stock_pide_cargar_lotes` | `s` | OMITIDA | No se ejecuta | — | Pendiente: módulo de descuentos no implementado (DEP-07b). |

---

## 4. Próximo paso

1. Crear los esqueletos de las apps `pedidos` y `proveedores` y las funciones de contacto (en `servicios.py` de cada módulo, lanzando `NotImplementedError`), previa aprobación del autor.
2. Implementar las operaciones del dominio de inventario, empezando por `FormulaCalculo.vigente()` y `dar_baja()`.
