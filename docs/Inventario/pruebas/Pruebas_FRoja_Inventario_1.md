# Pruebas — Fase roja 1 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Módulo** | Gestión de inventario (modelos) |
| **Pruebas** | `apps/inventario/tests/test_models.py` (CP-01 a CP-87) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Comando** | `pytest` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Pruebas en el proyecto | 87 funciones de prueba (222 casos con la parametrización), todas en `apps/inventario/tests/test_models.py` |
| Pruebas recolectadas | **0** |
| Pruebas ejecutadas | **0** |
| Errores | **1 error de recolección**, que impide ejecutar las 87 pruebas |
| Código de salida de pytest | **2** (`INTERRUPTED`: la ejecución se interrumpió por errores durante la recolección) |
| Tipo de error | **`ImportError`** |

**Interpretación.** Es un resultado esperado de la fase roja: las pruebas describen el modelo acordado en la documentación y el código actual todavía no lo implementa. En este caso el fallo ocurre **antes de ejecutar cualquier prueba**: pytest no puede cargar `conftest.py` porque importa clases que el modelo aún no tiene. Por eso todas las pruebas comparten el mismo error y todavía no se puede ver el fallo particular de cada una.

---

## 2. Detalle del error

| Campo | Valor |
|---|---|
| Etapa | Recolección de pruebas (`ERROR collecting apps/inventario/tests`) |
| Archivo | `apps/inventario/tests/conftest.py`, línea 14 |
| Instrucción | `from apps.inventario.models import (Categoria, FormulaCalculo, Marca, Modelo, ProductoEmpaquetado, Tamano)` |
| Tipo de error | `ImportError` |
| Mensaje | `cannot import name 'Categoria' from 'apps.inventario.models'` |
| Mensaje de pytest | `Interrupted: 1 error during collection` |

Python informa solo el primer nombre que no encuentra. Revisando cada nombre que importan las pruebas:

| Clase que importan las pruebas | ¿Existe en el modelo actual? | Origen del nombre |
|---|---|---|
| `Categoria` | **No** (el modelo actual usa `CategoriaProducto`) | MR, tabla `Categoria` |
| `Marca` | **No** (usa `MarcaProducto`) | MR, tabla `Marca` |
| `Modelo` | **No** (usa `ModeloProducto`) | MR, tabla `Modelo` |
| `Tamano` | **No** (usa `TamanoProducto`) | MR, tabla `Tamano` |
| `FormulaCalculo` | Sí | MR, tabla `formula_calculo` |
| `Producto` | Sí | MR, tabla `Producto` |
| `ProductoEmpaquetado` | Sí | MR, tabla `ProductoEmpaquetado` |
| `ProductoFraccionado` | Sí | MR, tabla `ProductoFraccionado` |

---

## 3. Resultado por prueba

Todas las pruebas quedan sin ejecutar por el mismo error de recolección.

| CP | Título | Prueba | Casos | Resultado | Tipo de error |
|---|---|---|---|---|---|
| CP-01 | Atributos de Producto | `TestEstructura::test_atributos_de_producto` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-02 | Atributos de ProductoEmpaquetado | `TestEstructura::test_atributos_de_producto_empaquetado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-03 | Atributos de ProductoFraccionado | `TestEstructura::test_atributos_de_producto_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-04 | Atributos de las clasificaciones | `TestEstructura::test_atributos_de_las_clasificaciones` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-05 | Atributos de la fórmula de cálculo | `TestEstructura::test_atributos_de_la_formula` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-06 | Fórmula vigente única | `TestFormulaCalculo::test_vigente_devuelve_siempre_la_misma_formula` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-07 | Valores por defecto de la fórmula | `TestFormulaCalculo::test_valores_por_defecto` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-08 | Cálculo del precio de venta | `TestFormulaCalculo::test_aplicar_calcula_el_precio_de_venta` | 3 | ERROR (no recolectada) | `ImportError` |
| CP-09 | Redondeo a dos decimales | `TestFormulaCalculo::test_aplicar_redondea_a_dos_decimales` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-10 | Modificar la fórmula con valores válidos | `TestFormulaCalculo::test_modificar_con_valores_validos` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-11 | Modificar la fórmula con valores inválidos | `TestFormulaCalculo::test_modificar_con_valores_invalidos` | 7 | ERROR (no recolectada) | `ImportError` |
| CP-12 | Modificar la fórmula recalcula todos los precios | `TestFormulaCalculo::test_modificar_recalcula_los_precios_de_todos_los_productos` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-13 | El recálculo omite productos con precio de compra 0 | `TestFormulaCalculo::test_recalcular_precios_omite_productos_con_precio_de_compra_cero` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-14 | La base rechaza parámetros fuera de rango | `TestFormulaCalculo::test_la_base_rechaza_valores_fuera_de_rango` | 3 | ERROR (no recolectada) | `ImportError` |
| CP-15 | Alta de una clasificación | `TestClasificaciones::test_crear_registra_la_clasificacion_activa` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-16 | Largo del nombre de una clasificación | `TestClasificaciones::test_largo_del_nombre` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-17 | Nombre repetido entre clasificaciones activas | `TestClasificaciones::test_nombre_repetido_entre_activas` | 12 | ERROR (no recolectada) | `ImportError` |
| CP-18 | Reutilizar el nombre de una clasificación dada de baja | `TestClasificaciones::test_nombre_dado_de_baja_puede_reutilizarse` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-19 | La base rechaza nombres repetidos entre activas | `TestClasificaciones::test_la_base_rechaza_nombres_repetidos_entre_activas` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-20 | Baja de una clasificación sin productos | `TestClasificaciones::test_dar_baja_sin_productos_asignados` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-21 | Baja de una clasificación con un producto activo | `TestClasificaciones::test_dar_baja_con_un_producto_activo_asignado` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-22 | Los productos dados de baja no cuentan como asignados | `TestClasificaciones::test_productos_dados_de_baja_no_cuentan_como_asignados` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-23 | Alta de una categoría raíz | `TestCategorias::test_crear_sin_padre_es_categoria_raiz` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-24 | Alta de una subcategoría | `TestCategorias::test_crear_con_padre_es_subcategoria` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-25 | Profundidad máxima de subcategorías | `TestCategorias::test_profundidad_maxima` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-26 | Subcategoría con el nombre de su padre | `TestCategorias::test_subcategoria_no_puede_llamarse_como_su_padre` | 3 | ERROR (no recolectada) | `ImportError` |
| CP-27 | Subcategoría con el nombre de otra raíz | `TestCategorias::test_subcategoria_puede_llamarse_como_otra_categoria_raiz` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-28 | Subcategorías hermanas con el mismo nombre | `TestCategorias::test_subcategorias_hermanas_no_repiten_nombre` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-29 | Subcategorías de padres distintos con el mismo nombre | `TestCategorias::test_subcategorias_de_padres_distintos_pueden_repetir_nombre` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-30 | Categorías raíz con el mismo nombre | `TestCategorias::test_categorias_raiz_no_repiten_nombre` | 2 | ERROR (no recolectada) | `ImportError` |
| CP-31 | Baja de una categoría con subcategorías | `TestCategorias::test_dar_baja_con_subcategorias` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-32 | La base rechaza subcategorías hermanas repetidas | `TestCategorias::test_la_base_rechaza_subcategorias_hermanas_repetidas` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-33 | Alta de un producto empaquetado | `TestAltaProductoEmpaquetado::test_alta_registra_los_datos_ingresados` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-34 | Precio de venta calculado en el alta | `TestAltaProductoEmpaquetado::test_alta_calcula_el_precio_de_venta` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-35 | Alta sin precio de compra | `TestAltaProductoEmpaquetado::test_alta_sin_precio_de_compra` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-36 | Con precio de compra 0 no se aplica la fórmula | `TestAltaProductoEmpaquetado::test_precio_de_compra_cero_no_usa_la_formula` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-37 | Valores por defecto de los datos opcionales | `TestAltaProductoEmpaquetado::test_valores_por_defecto_de_los_datos_opcionales` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-38 | Alta sin un dato obligatorio | `TestAltaProductoEmpaquetado::test_alta_sin_un_dato_obligatorio` | 8 | ERROR (no recolectada) | `ImportError` |
| CP-39 | Formato del código identificador | `TestAltaProductoEmpaquetado::test_formato_del_codigo` | 10 | ERROR (no recolectada) | `ImportError` |
| CP-40 | Código repetido | `TestAltaProductoEmpaquetado::test_codigo_repetido` | 2 | ERROR (no recolectada) | `ImportError` |
| CP-41 | Largo del nombre del producto | `TestAltaProductoEmpaquetado::test_largo_del_nombre` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-42 | Tipo de medición | `TestAltaProductoEmpaquetado::test_tipo_de_medicion` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-43 | Contenido por paquete | `TestAltaProductoEmpaquetado::test_contenido_del_paquete` | 9 | ERROR (no recolectada) | `ImportError` |
| CP-44 | Cantidad de reposición | `TestAltaProductoEmpaquetado::test_cantidad_de_reposicion` | 5 | ERROR (no recolectada) | `ImportError` |
| CP-45 | Cantidad en stock del empaquetado | `TestAltaProductoEmpaquetado::test_cantidad_en_stock` | 6 | ERROR (no recolectada) | `ImportError` |
| CP-46 | Precio de compra | `TestAltaProductoEmpaquetado::test_precio_de_compra` | 6 | ERROR (no recolectada) | `ImportError` |
| CP-47 | Umbral mínimo | `TestAltaProductoEmpaquetado::test_umbral_minimo` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-48 | Estado de stock registrado en el alta | `TestAltaProductoEmpaquetado::test_alta_registra_el_estado_de_stock` | 3 | ERROR (no recolectada) | `ImportError` |
| CP-49 | Cálculo del estado de stock | `TestEstadoStockEmpaquetado::test_calcular_estado_stock` | 7 | ERROR (no recolectada) | `ImportError` |
| CP-50 | El paquete fraccionable crea su fraccionado | `TestAltaProductoFraccionado::test_paquete_fraccionable_crea_su_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-51 | Nombre y código del fraccionado | `TestAltaProductoFraccionado::test_nombre_y_codigo_del_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-52 | Datos heredados del paquete | `TestAltaProductoFraccionado::test_hereda_los_datos_del_paquete` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-53 | Estado inicial del fraccionado | `TestAltaProductoFraccionado::test_estado_inicial_del_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-54 | Precio del fraccionado | `TestAltaProductoFraccionado::test_precio_del_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-55 | Paquete no fraccionable | `TestAltaProductoFraccionado::test_paquete_no_fraccionable_no_crea_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-56 | Paquete fraccionable sin código de fraccionado | `TestAltaProductoFraccionado::test_fraccionable_sin_codigo_del_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-57 | Código del fraccionado repetido | `TestAltaProductoFraccionado::test_codigo_del_fraccionado_repetido` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-58 | Formato del código del fraccionado | `TestAltaProductoFraccionado::test_formato_del_codigo_del_fraccionado` | 3 | ERROR (no recolectada) | `ImportError` |
| CP-59 | Nombre del fraccionado de 100 caracteres | `TestAltaProductoFraccionado::test_nombre_compuesto_de_cien_caracteres` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-60 | La base impide dos fraccionados del mismo paquete | `TestAltaProductoFraccionado::test_la_base_rechaza_dos_fraccionados_del_mismo_paquete` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-61 | Modificar los datos permitidos | `TestModificarEmpaquetado::test_modifica_los_datos_permitidos` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-62 | Recalcular el precio de venta al modificar | `TestModificarEmpaquetado::test_recalcula_el_precio_de_venta` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-63 | Propagar los cambios al fraccionado | `TestModificarEmpaquetado::test_propaga_los_cambios_al_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-64 | No alterar los datos propios del fraccionado | `TestModificarEmpaquetado::test_no_altera_los_datos_propios_del_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-65 | Precio de compra a 0 | `TestModificarEmpaquetado::test_precio_de_compra_a_cero` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-66 | Recalcular el estado de stock al modificar | `TestModificarEmpaquetado::test_recalcula_el_estado_de_stock` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-67 | Modificar con datos inválidos | `TestModificarEmpaquetado::test_datos_invalidos_no_modifican_el_producto` | 8 | ERROR (no recolectada) | `ImportError` |
| CP-68 | Modificar el umbral mínimo | `TestModificarUmbral::test_modifica_el_umbral_y_recalcula_el_estado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-69 | Valores del umbral mínimo | `TestModificarUmbral::test_valores_del_umbral` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-70 | Unidades que resultan de fraccionar | `TestFraccionar::test_unidades_al_fraccionar` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-71 | Fraccionar un paquete no fraccionable | `TestFraccionar::test_un_paquete_no_fraccionable_no_se_puede_fraccionar` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-72 | Descontar paquetes del stock | `TestFraccionar::test_descontar_stock` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-73 | Descontar una cantidad inválida | `TestFraccionar::test_descontar_stock_invalido` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-74 | Aumentar el stock del fraccionado | `TestFraccionar::test_aumentar_stock` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-75 | Aumentar el stock con valores inválidos | `TestFraccionar::test_aumentar_stock_valores` | 6 | ERROR (no recolectada) | `ImportError` |
| CP-76 | Modificar nombre y stock del fraccionado | `TestModificarFraccionado::test_modifica_nombre_y_stock` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-77 | Modificar el fraccionado con datos inválidos | `TestModificarFraccionado::test_datos_invalidos` | 3 | ERROR (no recolectada) | `ImportError` |
| CP-78 | Precisión del stock del fraccionado | `TestModificarFraccionado::test_precision_del_stock` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-79 | Sincronizar el fraccionado con su origen | `TestModificarFraccionado::test_sincronizar_con_origen` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-80 | Estados posibles del fraccionado | `TestEstadoStockFraccionado::test_calcular_estado_stock` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-81 | Baja de un paquete con fraccionado | `TestBajaProductos::test_baja_del_paquete_y_su_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-82 | Baja de un paquete sin fraccionado | `TestBajaProductos::test_baja_de_un_paquete_sin_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-83 | Baja del fraccionado | `TestBajaProductos::test_baja_del_fraccionado` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-84 | Guardar un dato inválido | `TestIntegridad::test_guardar_un_dato_invalido` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-85 | La base rechaza valores fuera de rango | `TestIntegridad::test_la_base_rechaza_valores_fuera_de_rango` | 4 | ERROR (no recolectada) | `ImportError` |
| CP-86 | La base rechaza códigos repetidos | `TestIntegridad::test_la_base_rechaza_codigos_repetidos` | 1 | ERROR (no recolectada) | `ImportError` |
| CP-87 | La base rechaza un producto sin tamaño | `TestIntegridad::test_la_base_rechaza_un_producto_sin_tamano` | 1 | ERROR (no recolectada) | `ImportError` |

---

## 4. Próximo paso

Para ver el fallo **propio** de cada prueba (por ejemplo, métodos inexistentes o valores distintos de los esperados), el modelo tiene que exponer al menos las clases con los nombres del MR. Ese cambio forma parte de la implementación y requiere la aprobación del autor. Después se registrará una nueva ejecución en `Pruebas_FRoja_Inventario_2.md`.
