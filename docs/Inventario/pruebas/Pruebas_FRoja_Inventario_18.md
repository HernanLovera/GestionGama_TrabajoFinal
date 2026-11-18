# Pruebas — Fase roja 18 (TDD) retroactiva — Inventario

| | |
|---|---|
| **Fecha** | 16/10/2026 |
| **Nombre anterior** | `Pruebas_FRoja_Inventario_2.md` (hasta el 16/10/2026) |
| **Módulo** | Gestión de inventario (modelos) |
| **Pruebas** | `apps/inventario/tests/test_models.py`: los 292 casos (118 CP) que pasan en la [fase verde 18](Pruebas_FVerde_Inventario_18.md), los mismos que verificó [Pruebas_Mutacion_Inventario_2](Pruebas_Mutacion_Inventario_2.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Primera fase roja del modelo** | [Pruebas_FRoja_Inventario_1.md](Pruebas_FRoja_Inventario_1.md) (09/10/2026: las pruebas no llegaron a ejecutarse por un `ImportError`) |
| **Pedido por** | Autor del proyecto (16/10/2026) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

> **Fase roja retroactiva.** Esta fase roja se hizo **después** de implementar el modelo, como una **medida de verificación extra** de las pruebas: cuando se escribieron, ya existía código implementado (parte del modelo era anterior a las pruebas, y la primera fase roja se detuvo en un error de importación), así que no se pudo ver a cada prueba fallar por su regla antes de implementarla. Esta ejecución reproduce ese momento: vacía, una por vez, cada pieza del modelo, como si todavía no se hubiera escrito, y registra cómo falla cada prueba.

---

## 1. Objetivo y método

**Qué es la fase roja.** En TDD, cada prueba se escribe antes que el código y se ejecuta para verla fallar: la funcionalidad todavía no existe. Ese fallo demuestra que la prueba depende de lo que dice verificar. Con el modelo ya implementado, ese momento solo se puede reproducir quitando lo implementado.

**Método: vaciado de piezas.**
1. **Copia aislada.** Se copió el proyecto al área temporal de trabajo, sin `venv`, `.git` ni `docs`, con su propia base de prueba (`test_gamagestion_roja2`). La línea base de la copia, con `--no-migrations`, da el mismo resultado que el proyecto: **292 pasan y 12 se omiten**.
2. **Catálogo de 49 piezas.** Cada pieza es una parte del modelo que en TDD se escribió para hacer pasar una prueba. "Vaciarla" deja el estado anterior a escribirla:
   - **Operaciones** (`crear`, `modificar`, `fraccionar`, `dar_baja`, `aplicar`, `calcular_estado_stock`, `sincronizar_con_origen`, etc.): el método queda con su nombre y su firma, pero sin cuerpo; devuelve `None`.
   - **Sobrescrituras** (`save`, `clean`, `validate_constraints`): queda solo el comportamiento por defecto de Django, como si la sobrescritura no se hubiera escrito.
   - **Especificación del MR de cada clase** (largos, precisión, únicos, opciones, valores por defecto, validadores, la relación uno a uno): los atributos quedan como un campo genérico.
   - **Datos obligatorios del MR** (NOT NULL): quedan opcionales.
   - **Restricciones de la base y validadores** (CHECK, UNIQUE, código alfanumérico): se quitan.
3. **Ejecución.** Para cada pieza vaciada se corrieron las pruebas del modelo (con `--no-migrations`, así la base de prueba también refleja la pieza vaciada) y se registró qué casos que pasaban **pasaron a fallar**, contando tanto las fallas como los errores de preparación. Después se restauró el archivo original de la copia.
4. **Cruce.** Para cada caso se buscó al menos una pieza **de su propia regla** (una que lo tenga entre sus CP esperados) que, vacía, lo haga fallar, y se registró el error.

**Ajuste de las listas de CP esperados.** El catálogo inicial asignaba a cada pieza los CP de su regla. Al ver los resultados, se completaron las listas con los CP que ejercitan la pieza a través de la operación que usan: por ejemplo, las validaciones del alta (CP-38 a CP-48) se prueban con `crear()`, y con `crear()` vacía no se rechaza nada, exactamente como al empezar el módulo. También se agregó la pieza V49 (datos obligatorios), porque CP-05 y CP-87 verifican la obligatoriedad, y la especificación genérica de Django ya es NOT NULL.

**Diferencias con la fase roja original.**

| | Fase roja original (TDD real) | Fase roja retroactiva |
|---|---|---|
| Qué faltaba | Todo lo que todavía no se había implementado, a la vez. | Una sola pieza por vez; el resto existe. |
| Qué muestra | Muchas pruebas fallaban por algo ajeno a su regla (el `ImportError` de la fase roja 1; los métodos que no existían en las siguientes). | La causa de cada falla queda aislada: si un caso falla, es por esa pieza. |
| Casos que verifican que algo **no** ocurra | Pasaban. | También pasan (sección 5.1): para ellos la evidencia es la verificación por mutación. |

**Comando por pieza** (en la copia): `pytest apps/inventario/tests/test_models.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Piezas vaciadas | **49** |
| Piezas que hacen fallar al menos un caso | **48** |
| Piezas que no hacen fallar ningún caso | **1** (sección 5.2) |
| Casos verificados (los que pasan) | **292** (118 CP) |
| Casos que fallan con una pieza vacía de su propia regla | **276** |
| Casos que no fallan con ninguna pieza de su regla | **16**: todos verifican que algo **no** ocurra o que algo **esté permitido** (sección 5.1) |

---

## 3. Resultado por caso de prueba

Cada uno de los 292 casos, con las piezas **de su propia regla** que, vacías, lo hacen fallar, y el error de una de ellas (la que menos casos afecta: la más específica). La última columna cuenta las piezas de otras reglas que también lo hacen fallar (por ejemplo, `crear()`, que usan casi todas las preparaciones).

| CP | Caso | Piezas de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-01 | `test_atributos_de_producto` | V17, V49 | V49: `AssertionError`: Producto.cod_producto.null | 0 |
| CP-02 | `test_atributos_de_producto_empaquetado` | V23 | V23: `AssertionError`: ProductoEmpaquetado.precio_compra.max_digits | 1 |
| CP-03 | `test_atributos_de_producto_fraccionado` | V37 | V37: `AssertionError`: ProductoFraccionado.producto_origen.one_to_one | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Categoria]` | V09 | V09: `AssertionError`: Categoria.nombre.max_length | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Marca]` | V09 | V09: `AssertionError`: Marca.nombre.max_length | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Modelo]` | V09 | V09: `AssertionError`: Modelo.nombre.max_length | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Tamano]` | V09 | V09: `AssertionError`: Tamano.nombre.max_length | 0 |
| CP-05 | `test_atributos_de_la_formula` | V49 | V49: `AssertionError`: FormulaCalculo.iva.null | 0 |
| CP-06 | `test_vigente_devuelve_siempre_la_misma_formula` | V03 | V03: `AttributeError`: 'NoneType' object has no attribute 'pk' | 2 |
| CP-07 | `test_valores_por_defecto` | V03 | V03: `AttributeError`: 'NoneType' object has no attribute 'iva' | 2 |
| CP-08 | `test_aplicar_calcula_el_precio_de_venta[precio_compra0-esperado0]` | V04, V05 | V04: `TypeError`: unsupported operand type(s) for *: 'decimal.Decimal' and 'NoneType' | 3 |
| CP-08 | `test_aplicar_calcula_el_precio_de_venta[precio_compra1-esperado1]` | V04, V05 | V04: `TypeError`: unsupported operand type(s) for *: 'decimal.Decimal' and 'NoneType' | 3 |
| CP-08 | `test_aplicar_calcula_el_precio_de_venta[precio_compra2-esperado2]` | V04, V05 | V04: `TypeError`: unsupported operand type(s) for *: 'decimal.Decimal' and 'NoneType' | 3 |
| CP-09 | `test_aplicar_redondea_a_dos_decimales` | V05 | V05: `AssertionError`: assert None == Decimal('0.74') | 4 |
| CP-10 | `test_modificar_con_valores_validos[1-1]` | V06 | V06: `assert None is <FormulaCalculo: (100% + 21% + 103%) / 100 = 2.24>` | 3 |
| CP-10 | `test_modificar_con_valores_validos[10-40]` | V06 | V06: `assert None is <FormulaCalculo: (100% + 21% + 103%) / 100 = 2.24>` | 3 |
| CP-10 | `test_modificar_con_valores_validos[21-500]` | V06 | V06: `assert None is <FormulaCalculo: (100% + 21% + 103%) / 100 = 2.24>` | 3 |
| CP-10 | `test_modificar_con_valores_validos[99-1]` | V06 | V06: `assert None is <FormulaCalculo: (100% + 21% + 103%) / 100 = 2.24>` | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[0-50-iva]` | V02, V06, V18 | V02: `IntegrityError`: el nuevo registro para la relación «inventario_formulacalculo» viola la restricción «check» «formula_iva_entre_1_y_99» | 2 |
| CP-11 | `test_modificar_con_valores_invalidos[10.5-50-iva]` | V02, V06, V18 | V02: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-11 | `test_modificar_con_valores_invalidos[100-50-iva]` | V02, V06, V18 | V02: `IntegrityError`: el nuevo registro para la relación «inventario_formulacalculo» viola la restricción «check» «formula_iva_entre_1_y_99» | 2 |
| CP-11 | `test_modificar_con_valores_invalidos[21-0-ganancia]` | V02, V06, V18 | V02: `IntegrityError`: el nuevo registro para la relación «inventario_formulacalculo» viola la restricción «check» «formula_ganancia_mayor_a_cero» | 2 |
| CP-11 | `test_modificar_con_valores_invalidos[21-7.5-ganancia]` | V02, V06, V18 | V02: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-11 | `test_modificar_con_valores_invalidos[21-None-ganancia]` | V02, V06, V18 | V02: `IntegrityError`: el valor nulo en la columna «ganancia» de la relación «inventario_formulacalculo» viola la restricción “not-null” | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[None-50-iva]` | V02, V06, V18 | V02: `IntegrityError`: el valor nulo en la columna «iva» de la relación «inventario_formulacalculo» viola la restricción “not-null” | 3 |
| CP-12 | `test_modificar_recalcula_los_precios_de_todos_los_productos` | V06, V07 | V07: `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') | 19 |
| CP-13 | `test_recalcular_precios_omite_productos_con_precio_de_compra_cero` | V07 | V07: `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') | 12 |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[ganancia-0]` | V08 | V08: `Failed`: DID NOT RAISE IntegrityError | 3 |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[iva-0]` | V08 | V08: `Failed`: DID NOT RAISE IntegrityError | 3 |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[iva-100]` | V08 | V08: `Failed`: DID NOT RAISE IntegrityError | 3 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Categoria]` | V09 | V09: `RelatedObjectDoesNotExist`: Categoria has no padre. | 0 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Marca]` | V09 | V09: `ValidationError`: {'baja': ['El valor de “None” debe ser Verdadero o Falso.']} | 0 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Modelo]` | V09 | V09: `ValidationError`: {'baja': ['El valor de “None” debe ser Verdadero o Falso.']} | 0 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Tamano]` | V09 | V09: `ValidationError`: {'baja': ['El valor de “None” debe ser Verdadero o Falso.']} | 0 |
| CP-16 | `test_largo_del_nombre[Categoria]` | V10 | V10: `DataError`: el valor es demasiado largo para el tipo character varying(30) | 1 |
| CP-16 | `test_largo_del_nombre[Marca]` | V10 | V10: `DataError`: el valor es demasiado largo para el tipo character varying(30) | 1 |
| CP-16 | `test_largo_del_nombre[Modelo]` | V10 | V10: `DataError`: el valor es demasiado largo para el tipo character varying(30) | 1 |
| CP-16 | `test_largo_del_nombre[Tamano]` | V10 | V10: `DataError`: el valor es demasiado largo para el tipo character varying(30) | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Categoria]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Marca]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Modelo]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Tamano]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Categoria]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Marca]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Modelo]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Tamano]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Categoria]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Marca]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Modelo]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Tamano]` | V10, V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Categoria]` | V14 | V14: `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} | 3 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Marca]` | V14 | V14: `ValidationError`: {'nombre': ['Ya existe una marca con ese nombre.']} | 2 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Modelo]` | V14 | V14: `ValidationError`: {'nombre': ['Ya existe un modelo con ese nombre.']} | 2 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Tamano]` | V14 | V14: `ValidationError`: {'nombre': ['Ya existe un tamaño con ese nombre.']} | 2 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Categoria]` | V12 | V12: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Marca]` | V12 | V12: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Modelo]` | V12 | V12: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Tamano]` | V12 | V12: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Categoria]` | V14 | V14: `assert False is True` | 3 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Marca]` | V14 | V14: `assert False is True` | 2 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Modelo]` | V14 | V14: `assert False is True` | 2 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Tamano]` | V14 | V14: `assert False is True` | 2 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[categoria]` | V13, V14 | V13: `AttributeError`: 'NoneType' object has no attribute 'exists' | 11 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[marca]` | V13, V14 | V13: `AttributeError`: 'NoneType' object has no attribute 'exists' | 11 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[modelo]` | V13, V14 | V13: `AttributeError`: 'NoneType' object has no attribute 'exists' | 11 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[tamano]` | V13, V14 | V13: `AttributeError`: 'NoneType' object has no attribute 'exists' | 11 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[categoria]` | V13 | V13: `TypeError`: 'NoneType' object is not iterable | 14 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[marca]` | V13 | V13: `TypeError`: 'NoneType' object is not iterable | 13 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[modelo]` | V13 | V13: `TypeError`: 'NoneType' object is not iterable | 13 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[tamano]` | V13 | V13: `TypeError`: 'NoneType' object is not iterable | 13 |
| CP-23 | `test_crear_sin_padre_es_categoria_raiz` | V09 | V09: `RelatedObjectDoesNotExist`: Categoria has no padre. | 0 |
| CP-24 | `test_crear_con_padre_es_subcategoria` | V16 | V16: `TypeError`: 'NoneType' object is not iterable | 1 |
| CP-25 | `test_profundidad_maxima` | V10, V15 | V15: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[HERRAMIENTAS]` | V10, V15 | V15: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[Herramientas]` | V10, V15 | V15: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[herramientas]` | V10, V15 | V15: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-27 | `test_subcategoria_puede_llamarse_como_otra_categoria_raiz` | **ninguna de su regla** | V09: `RelatedObjectDoesNotExist`: Categoria has no padre. | 1 |
| CP-28 | `test_subcategorias_hermanas_no_repiten_nombre` | V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 5 |
| CP-29 | `test_subcategorias_de_padres_distintos_pueden_repetir_nombre` | **ninguna de su regla** | V09: `RelatedObjectDoesNotExist`: Categoria has no padre. | 1 |
| CP-30 | `test_categorias_raiz_no_repiten_nombre[Herramientas]` | V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-30 | `test_categorias_raiz_no_repiten_nombre[herramientas]` | V11, V12 | V11: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-31 | `test_dar_baja_con_subcategorias` | V14, V16 | V16: `AttributeError`: 'NoneType' object has no attribute 'exists' | 2 |
| CP-32 | `test_la_base_rechaza_subcategorias_hermanas_repetidas` | V12 | V12: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-33 | `test_alta_registra_los_datos_ingresados` | V22, V26 | V22: `AssertionError`: assert '' == 'Empaquetado' | 11 |
| CP-34 | `test_alta_calcula_el_precio_de_venta` | V04, V25, V26, V33 | V25: `AssertionError`: assert Decimal('0.00') == Decimal('2240.00') | 8 |
| CP-35 | `test_alta_sin_precio_de_compra` | V26, V33 | V33: `IntegrityError`: el valor nulo en la columna «precio_venta» de la relación «inventario_producto» viola la restricción “not-null” | 6 |
| CP-36 | `test_precio_de_compra_cero_da_precio_de_venta_cero` | V26, V33 | V33: `IntegrityError`: el valor nulo en la columna «precio_venta» de la relación «inventario_producto» viola la restricción “not-null” | 7 |
| CP-37 | `test_valores_por_defecto_de_los_datos_opcionales` | V23, V26 | V23: `ValidationError`: {'umbral_minimo': ['Este campo no puede ser nulo.'], 'cant_reposicion': ['Este campo no puede ser nulo.']} | 10 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[cant_paquete]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[categoria]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[cod_producto]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[marca]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[modelo]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[nombre]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[tamano]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[tipo_medicion]` | V26, V49 | V49: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-39 | `test_formato_del_codigo[ TOR001-False]` | V17, V19, V26 | V19: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-39 | `test_formato_del_codigo[-False]` | V26 | V26: `Failed`: DID NOT RAISE ValidationError | 9 |
| CP-39 | `test_formato_del_codigo[7791234567890-True]` | V17, V26 | V17: `ValidationError`: {'precio_venta': ['Este campo no puede ser nulo.'], 'estado_stock': ['Este campo no puede estar en blanco.'], 'baja': ['El valor de “None” d… | 9 |
| CP-39 | `test_formato_del_codigo[TOR 001-False]` | V17, V19, V26 | V19: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-39 | `test_formato_del_codigo[TOR#01-False]` | V17, V19, V26 | V19: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-39 | `test_formato_del_codigo[TOR-001-False]` | V17, V19, V26 | V19: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-39 | `test_formato_del_codigo[TOR.01-False]` | V17, V19, V26 | V19: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-39 | `test_formato_del_codigo[TOR001-F-False]` | V17, V19, V26 | V19: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-39 | `test_formato_del_codigo[TOR001-True]` | V17, V26 | V17: `ValidationError`: {'precio_venta': ['Este campo no puede ser nulo.'], 'estado_stock': ['Este campo no puede estar en blanco.'], 'baja': ['El valor de “None” d… | 9 |
| CP-39 | `test_formato_del_codigo[a1-True]` | V17, V26 | V17: `ValidationError`: {'precio_venta': ['Este campo no puede ser nulo.'], 'estado_stock': ['Este campo no puede estar en blanco.'], 'baja': ['El valor de “None” d… | 9 |
| CP-40 | `test_codigo_repetido[CLV001F]` | V17, V26 | V26: `Failed`: DID NOT RAISE ValidationError | 15 |
| CP-40 | `test_codigo_repetido[CLV001]` | V17, V26 | V26: `Failed`: DID NOT RAISE ValidationError | 14 |
| CP-41 | `test_largo_del_nombre` | V17, V26 | V17: `ValidationError`: {'precio_venta': ['Este campo no puede ser nulo.'], 'estado_stock': ['Este campo no puede estar en blanco.'], 'baja': ['El valor de “None” d… | 10 |
| CP-42 | `test_tipo_de_medicion[-False]` | V26 | V26: `Failed`: DID NOT RAISE ValidationError | 9 |
| CP-42 | `test_tipo_de_medicion[Litros-False]` | V17, V26 | V17: `AssertionError`: assert 'tipo_medicion' in {'baja', 'estado_stock', 'precio_venta'} | 8 |
| CP-42 | `test_tipo_de_medicion[Peso-True]` | V17, V26 | V17: `ValidationError`: {'precio_venta': ['Este campo no puede ser nulo.'], 'estado_stock': ['Este campo no puede estar en blanco.'], 'baja': ['El valor de “None” d… | 9 |
| CP-42 | `test_tipo_de_medicion[Unidades-True]` | V17, V26 | V17: `ValidationError`: {'precio_venta': ['Este campo no puede ser nulo.'], 'estado_stock': ['Este campo no puede estar en blanco.'], 'baja': ['El valor de “None” d… | 9 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido5-True]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_paquete' | 10 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido6-True]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_paquete' | 10 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido7-False]` | V23, V26 | V23: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido8-False]` | V23, V26 | V23: `AssertionError`: assert 'cant_paquete' in {'__all__'} | 8 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido0-True]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_paquete' | 10 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido1-True]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_paquete' | 10 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido2-False]` | V26, V32 | V32: `Failed`: DID NOT RAISE ValidationError | 4 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido3-False]` | V23, V26 | V23: `AssertionError`: assert 'cant_paquete' in {'__all__'} | 8 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido4-False]` | V23, V26 | V23: `AssertionError`: assert 'cant_paquete' in {'__all__'} | 8 |
| CP-44 | `test_cantidad_de_reposicion[-5-False]` | V18, V25, V26 | V25: `IntegrityError`: el nuevo registro para la relación «inventario_productoempaquetado» viola la restricción «check» «empaquetado_cant_reposicion_positiva» | 6 |
| CP-44 | `test_cantidad_de_reposicion[0-False]` | V18, V23, V25, V26 | V23: `AssertionError`: assert 'cant_reposicion' in {'__all__'} | 6 |
| CP-44 | `test_cantidad_de_reposicion[1-True]` | V18, V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_reposicion' | 9 |
| CP-44 | `test_cantidad_de_reposicion[2.5-False]` | V18, V25, V26 | V25: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-44 | `test_cantidad_de_reposicion[50-True]` | V18, V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_reposicion' | 9 |
| CP-45 | `test_cantidad_en_stock[Peso-stock4-True]` | V18, V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_stock' | 9 |
| CP-45 | `test_cantidad_en_stock[Peso-stock5-False]` | V18, V21, V26 | V21: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock0-True]` | V18, V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_stock' | 9 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock1-True]` | V18, V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'cant_stock' | 9 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock2-False]` | V18, V26 | V26: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock3-False]` | V18, V21, V26 | V21: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-46 | `test_precio_de_compra[precio0-True]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'precio_compra' | 10 |
| CP-46 | `test_precio_de_compra[precio1-True]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'precio_compra' | 10 |
| CP-46 | `test_precio_de_compra[precio2-True]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'precio_compra' | 10 |
| CP-46 | `test_precio_de_compra[precio3-False]` | V23, V26 | V23: `AssertionError`: assert 'precio_compra' in {'__all__'} | 8 |
| CP-46 | `test_precio_de_compra[precio4-False]` | V23, V26 | V23: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-46 | `test_precio_de_compra[precio5-False]` | V23, V26 | V23: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-47 | `test_umbral_minimo[-1-False]` | V18, V25, V26 | V25: `IntegrityError`: el nuevo registro para la relación «inventario_productoempaquetado» viola la restricción «check» «inventario_productoempaquetado_umbral_mini… | 6 |
| CP-47 | `test_umbral_minimo[0-True]` | V18, V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'umbral_minimo' | 9 |
| CP-47 | `test_umbral_minimo[2.5-False]` | V18, V25, V26 | V25: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-47 | `test_umbral_minimo[30-True]` | V18, V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'umbral_minimo' | 9 |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock0-10-Stock ideal]` | V25, V26, V34 | V25: `AssertionError`: assert 'Sin stock' == 'Stock ideal' | 9 |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock1-10-Stock bajo]` | V25, V26, V34 | V25: `AssertionError`: assert 'Sin stock' == 'Stock bajo' | 9 |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock2-10-Sin stock]` | V26, V34 | V34: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 9 |
| CP-49 | `test_calcular_estado_stock[stock0-30-Stock ideal]` | V34 | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-49 | `test_calcular_estado_stock[stock1-30-Stock ideal]` | V34 | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-49 | `test_calcular_estado_stock[stock2-30-Stock bajo]` | V34 | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-49 | `test_calcular_estado_stock[stock3-30-Stock bajo]` | V34 | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-49 | `test_calcular_estado_stock[stock4-30-Sin stock]` | V34 | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-49 | `test_calcular_estado_stock[stock5-0-Sin stock]` | V34 | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-49 | `test_calcular_estado_stock[stock6-0-Stock ideal]` | V34 | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-50 | `test_paquete_fraccionable_crea_su_fraccionado` | V26, V39 | V39: `RelatedObjectDoesNotExist`: ProductoEmpaquetado has no producto_fraccionado.. Did you mean: 'productofraccionado'? | 14 |
| CP-51 | `test_nombre_y_codigo_del_fraccionado` | V39 | V39: preparación: `RelatedObjectDoesNotExist`: ProductoEmpaquetado has no producto_fraccionado.. Did you mean: 'productofraccionado'? | 15 |
| CP-52 | `test_hereda_los_datos_del_paquete[paquete_expirable]` | V44 | V44: `ValidationError`: {'modelo': ['Este campo no puede ser nulo.'], 'marca': ['Este campo no puede ser nulo.'], 'categoria': ['Este campo no puede ser nulo.'], 't… | 15 |
| CP-52 | `test_hereda_los_datos_del_paquete[paquete_fraccionable]` | V44 | V44: `ValidationError`: {'modelo': ['Este campo no puede ser nulo.'], 'marca': ['Este campo no puede ser nulo.'], 'categoria': ['Este campo no puede ser nulo.'], 't… | 15 |
| CP-53 | `test_estado_inicial_del_fraccionado` | V22, V38, V39, V43 | V22: `AssertionError`: assert '' == 'Fraccionado' | 13 |
| CP-54 | `test_precio_del_fraccionado` | V38, V45, V46 | V45: `AssertionError`: assert Decimal('0.00') == Decimal('22.40') | 15 |
| CP-55 | `test_paquete_no_fraccionable_no_crea_fraccionado` | **ninguna de su regla** | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-56 | `test_fraccionable_sin_codigo_del_fraccionado` | V39 | V39: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-57 | `test_codigo_del_fraccionado_repetido` | V39 | V39: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV 001F]` | V19, V39 | V19: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV#1]` | V19, V39 | V19: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV-001F]` | V19, V39 | V19: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-59 | `test_nombre_compuesto_de_cien_caracteres` | V39 | V39: `RelatedObjectDoesNotExist`: ProductoEmpaquetado has no producto_fraccionado.. Did you mean: 'productofraccionado'? | 15 |
| CP-60 | `test_la_base_rechaza_dos_fraccionados_del_mismo_paquete` | V37 | V37: preparación: `AttributeError`: 'RelatedManager' object has no attribute 'sincronizar_con_origen' | 15 |
| CP-61 | `test_modifica_los_datos_permitidos` | V27 | V27: `AssertionError`: nombre | 11 |
| CP-62 | `test_recalcula_el_precio_de_venta` | V25, V27, V33 | V27: `AssertionError`: assert Decimal('2240.00') == Decimal('4480.00') | 10 |
| CP-63 | `test_propaga_los_cambios_al_fraccionado` | V25, V27, V35, V44, V46 | V35: `assert <Marca: Bahco> == <Marca: Fischer>` | 15 |
| CP-64 | `test_no_altera_los_datos_propios_del_fraccionado` | **ninguna de su regla** | V40: `AssertionError`: assert 'Caja de clav...as - a granel' == 'Clavos sueltos' | 17 |
| CP-65 | `test_precio_de_compra_vacio_o_cero` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 19 |
| CP-66 | `test_recalcula_el_estado_de_stock` | V27, V34 | V27: `AssertionError`: assert 'Stock ideal' == 'Stock bajo' | 11 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-0]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-None]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_stock-None]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_stock-valor0]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_stock-valor1]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[categoria-None]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[marca-None]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[modelo-None]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-None]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor2]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor3]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[tamano-None]` | V27 | V27: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-68 | `test_modifica_el_umbral_y_recalcula_el_estado` | V28, V34 | V28: `assert None == <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>` | 11 |
| CP-69 | `test_valores_del_umbral[-1-False]` | V28 | V28: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-69 | `test_valores_del_umbral[0-True]` | V28 | V28: `assert 10 == 0` | 11 |
| CP-69 | `test_valores_del_umbral[2.5-False]` | V28 | V28: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-69 | `test_valores_del_umbral[None-False]` | V28 | V28: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-70 | `test_unidades_al_fraccionar` | V29 | V29: `AssertionError`: assert None == Decimal('200') | 15 |
| CP-71 | `test_un_paquete_no_fraccionable_no_se_puede_fraccionar` | V29 | V29: `Failed`: DID NOT RAISE ValidationError | 11 |
| CP-72 | `test_descontar_stock[35-unidades_esperadas0-stock0-Stock bajo]` | V30 | V30: `AssertionError`: assert None == Decimal('3500') | 17 |
| CP-72 | `test_descontar_stock[40-unidades_esperadas1-stock1-Sin stock]` | V30 | V30: `AssertionError`: assert None == Decimal('4000') | 16 |
| CP-73 | `test_descontar_stock_invalido[-1]` | V18, V30 | V30: `Failed`: DID NOT RAISE ValidationError | 14 |
| CP-73 | `test_descontar_stock_invalido[0]` | V18, V30 | V30: `Failed`: DID NOT RAISE ValidationError | 14 |
| CP-73 | `test_descontar_stock_invalido[1.5]` | V18, V30 | V30: `Failed`: DID NOT RAISE ValidationError | 14 |
| CP-73 | `test_descontar_stock_invalido[41]` | V18, V30 | V30: `Failed`: DID NOT RAISE ValidationError | 14 |
| CP-74 | `test_aumentar_stock` | V38, V41 | V41: `assert None is <ProductoFraccionado: CLV001F — Caja de clavos 2 pulgadas - a granel>` | 15 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad0-True]` | V41 | V41: `AssertionError`: assert Decimal('0.00') == Decimal('5') | 16 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad1-False]` | V41 | V41: `Failed`: DID NOT RAISE ValidationError | 17 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad2-False]` | V41 | V41: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad3-False]` | V41 | V41: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-75 | `test_aumentar_stock_valores[fraccionado_por_peso-cantidad4-True]` | V41, V42 | V42: `ValidationError`: {'cant_stock': ['La cantidad en stock debe ser un número entero.']} | 16 |
| CP-75 | `test_aumentar_stock_valores[fraccionado_por_peso-cantidad5-False]` | V41 | V41: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-76 | `test_modifica_nombre_y_stock` | V40 | V40: `AssertionError`: assert 'Caja de clav...as - a granel' == 'Clavos sueltos 2 pulgadas' | 16 |
| CP-77 | `test_datos_invalidos[-stock0-nombre]` | V40 | V40: `Failed`: DID NOT RAISE ValidationError | 17 |
| CP-77 | `test_datos_invalidos[Clavos-None-cant_stock]` | V40 | V40: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-77 | `test_datos_invalidos[Clavos-stock2-cant_stock]` | V40 | V40: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-77 | `test_datos_invalidos[None-stock1-nombre]` | V40 | V40: `Failed`: DID NOT RAISE ValidationError | 17 |
| CP-78 | `test_precision_del_stock[fraccionado-stock0-True]` | V40 | V40: `AssertionError`: assert Decimal('0.00') == Decimal('8') | 16 |
| CP-78 | `test_precision_del_stock[fraccionado-stock1-False]` | V21, V40 | V21: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-78 | `test_precision_del_stock[fraccionado_por_peso-stock2-True]` | V40, V42 | V42: `ValidationError`: {'cant_stock': ['La cantidad en stock debe ser un número entero.']} | 16 |
| CP-78 | `test_precision_del_stock[fraccionado_por_peso-stock3-False]` | V40 | V40: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-79 | `test_sincronizar_con_origen` | V44, V46 | V44: preparación: `ValidationError`: {'modelo': ['Este campo no puede ser nulo.'], 'marca': ['Este campo no puede ser nulo.'], 'categoria': ['Este campo no puede ser nulo.'], 't… | 16 |
| CP-80 | `test_calcular_estado_stock[fraccionado-stock0-Sin stock]` | V43 | V43: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 15 |
| CP-80 | `test_calcular_estado_stock[fraccionado-stock1-Stock ideal]` | V43 | V43: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 15 |
| CP-80 | `test_calcular_estado_stock[fraccionado-stock2-Stock ideal]` | V43 | V43: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 15 |
| CP-80 | `test_calcular_estado_stock[fraccionado_por_peso-stock3-Stock ideal]` | V43 | V43: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 15 |
| CP-81 | `test_baja_del_paquete_y_su_fraccionado` | V36, V48 | V48: `assert False is True` | 16 |
| CP-82 | `test_baja_de_un_paquete_sin_fraccionado` | V36 | V36: `assert False is True` | 11 |
| CP-83 | `test_el_fraccionado_no_se_da_de_baja_por_separado` | V48 | V48: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-84 | `test_guardar_un_dato_invalido` | V21 | V21: `Failed`: DID NOT RAISE ValidationError | 12 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_paquete-valor2]` | V24 | V24: `Failed`: DID NOT RAISE IntegrityError | 11 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_reposicion-0]` | V24 | V24: `Failed`: DID NOT RAISE IntegrityError | 11 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_stock-valor0]` | V20 | V20: `Failed`: DID NOT RAISE IntegrityError | 11 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[precio_compra-valor1]` | V24 | V24: `Failed`: DID NOT RAISE IntegrityError | 11 |
| CP-86 | `test_la_base_rechaza_codigos_repetidos` | V17 | V17: preparación: `ValidationError`: {'precio_venta': ['Este campo no puede ser nulo.'], 'estado_stock': ['Este campo no puede estar en blanco.'], 'baja': ['El valor de “None” d… | 14 |
| CP-87 | `test_la_base_rechaza_un_producto_sin_tamano` | V49 | V49: `Failed`: DID NOT RAISE IntegrityError | 11 |
| CP-88 | `test_baja_rechazada_por_pedido_pendiente` | V36 | V36: `Failed`: DID NOT RAISE ValidationError | 11 |
| CP-89 | `test_baja_rechazada_por_consulta_pendiente` | V36 | V36: `Failed`: DID NOT RAISE ValidationError | 11 |
| CP-90 | `test_baja_rechazada_por_reserva_pendiente_del_paquete` | V36 | V36: `Failed`: DID NOT RAISE ValidationError | 11 |
| CP-91 | `test_baja_rechazada_por_reserva_pendiente_del_fraccionado` | V36 | V36: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-92 | `test_baja_correcta_consulta_y_avisa_a_descuentos` | V36 | V36: `AssertionError`: Expected 'producto_en_pedido_pendiente' to be called once. Called 0 times. | 17 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[consultas]` | V36 | V36: `Failed`: DID NOT RAISE RuntimeError | 16 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[descuentos]` | V36 | V36: `Failed`: DID NOT RAISE RuntimeError | 16 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[pedidos]` | V36 | V36: `Failed`: DID NOT RAISE RuntimeError | 16 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[reservas]` | V36 | V36: `Failed`: DID NOT RAISE RuntimeError | 16 |
| CP-94 | `test_baja_de_un_producto_ya_dado_de_baja[paquete]` | V36 | V36: `Failed`: DID NOT RAISE ValidationError | 11 |
| CP-94 | `test_baja_de_un_producto_ya_dado_de_baja[paquete_fraccionable]` | V36, V48 | V48: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Categoria]` | V14 | V14: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Marca]` | V14 | V14: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Modelo]` | V14 | V14: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Tamano]` | V14 | V14: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-96 | `test_fraccionar_bajo_el_umbral_inicia_la_reposicion` | V25, V31 | V31: `AssertionError`: Expected 'iniciar_reposicion_automatica' to be called once. Called 0 times. | 18 |
| CP-97 | `test_fraccionar_sin_quedar_bajo_el_umbral_no_la_inicia[1]` | **ninguna de su regla** | V29: `ValidationError`: {'cant_stock': ['La cantidad a aumentar debe ser mayor a 0.']} | 18 |
| CP-97 | `test_fraccionar_sin_quedar_bajo_el_umbral_no_la_inicia[30]` | **ninguna de su regla** | V29: `ValidationError`: {'cant_stock': ['La cantidad a aumentar debe ser mayor a 0.']} | 18 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[alta]` | **ninguna de su regla** | V34: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 10 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[cambiar_formula]` | **ninguna de su regla** | V26: `AttributeError`: 'NoneType' object has no attribute 'modificar' | 11 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_stock]` | **ninguna de su regla** | V26: `AttributeError`: 'NoneType' object has no attribute 'modificar' | 11 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_umbral]` | **ninguna de su regla** | V26: `AttributeError`: 'NoneType' object has no attribute 'modificar_umbral' | 11 |
| CP-99 | `test_falla_de_la_reposicion_no_deshace_el_fraccionamiento` | V31 | V31: `AssertionError`: Expected 'iniciar_reposicion_automatica' to have been called once. Called 0 times. | 20 |
| CP-100 | `test_alta_de_un_producto_expirable_solicita_su_descuento[None]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'producto_fraccionado' | 15 |
| CP-100 | `test_alta_de_un_producto_expirable_solicita_su_descuento[descuento creado]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'producto_fraccionado' | 15 |
| CP-101 | `test_alta_de_un_producto_no_expirable` | **ninguna de su regla** | V43: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 14 |
| CP-102 | `test_falla_del_modulo_de_descuentos_en_el_alta` | V26 | V26: `Failed`: DID NOT RAISE RuntimeError | 14 |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[fraccionado]` | V38 | V38: preparación: `IntegrityError`: el valor nulo en la columna «modelo_id» de la relación «inventario_producto» viola la restricción “not-null” | 16 |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[paquete]` | V25, V38 | V25: `AssertionError`: Expected 'solicitar_carga_de_lotes' to be called once. Called 0 times. | 15 |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[fraccionado]` | V38 | V38: preparación: `IntegrityError`: el valor nulo en la columna «modelo_id» de la relación «inventario_producto» viola la restricción “not-null” | 16 |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[paquete]` | V25, V38 | V25: `AssertionError`: Expected 'descontar_unidades_de_lotes' to be called once. Called 0 times. | 15 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[alta]` | **ninguna de su regla** | V43: preparación: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” | 14 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[fraccionar]` | **ninguna de su regla** | V29: `ValidationError`: {'cant_stock': ['La cantidad a aumentar debe ser mayor a 0.']} | 18 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[no_expirable]` | **ninguna de su regla** | V26: `AttributeError`: 'NoneType' object has no attribute 'modificar' | 15 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[sin_cambio_de_stock]` | **ninguna de su regla** | V26: `AttributeError`: 'NoneType' object has no attribute 'modificar' | 15 |
| CP-113 | `test_codigo_de_fraccionado_en_un_paquete_no_fraccionable` | V26 | V26: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-114 | `test_precio_de_venta_fuera_de_rango[19879-precio0-venta0]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'refresh_from_db' | 12 |
| CP-114 | `test_precio_de_venta_fuera_de_rango[19879-precio1-None]` | V26, V32 | V32: `DataError`: desbordamiento de campo numeric | 9 |
| CP-114 | `test_precio_de_venta_fuera_de_rango[9979-precio2-venta2]` | V26 | V26: `AttributeError`: 'NoneType' object has no attribute 'refresh_from_db' | 12 |
| CP-115 | `test_precio_de_venta_fuera_de_rango_al_modificar[precio0-True]` | V27 | V27: `AssertionError`: assert Decimal('200000.00') == Decimal('9999999998.00') | 13 |
| CP-115 | `test_precio_de_venta_fuera_de_rango_al_modificar[precio1-False]` | V27, V32 | V32: `DataError`: desbordamiento de campo numeric | 13 |
| CP-116 | `test_formula_que_supera_el_precio_de_venta_maximo[9879-True]` | V06, V07 | V07: `AssertionError`: assert Decimal('223999999.98') == Decimal('9999999999.00') | 12 |
| CP-116 | `test_formula_que_supera_el_precio_de_venta_maximo[9880-False]` | V06, V07 | V07: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-117 | `test_recalculo_omite_productos_dados_de_baja` | V07 | V07: `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') | 21 |
| CP-118 | `test_aplicar_redondea_la_mitad_hacia_arriba[precio_compra0-esperado0]` | V05 | V05: `AssertionError`: assert None == Decimal('0.03') | 5 |
| CP-118 | `test_aplicar_redondea_la_mitad_hacia_arriba[precio_compra1-esperado1]` | V05 | V05: `AssertionError`: assert None == Decimal('0.08') | 5 |
| CP-119 | `test_precio_del_fraccionado_redondea_la_mitad_hacia_arriba` | V45 | V45: `AssertionError`: assert Decimal('0.00') == Decimal('0.03') | 17 |
| CP-120 | `test_fraccionar` | V31 | V31: `assert None == (<ProductoEmpaquetado: CLV001 — Caja de clavos 2 pulgadas>, <ProductoFraccionado: CLV001F — Caja de clavos 2 pulgadas - a gra…` | 20 |
| CP-121 | `test_fraccionar_cantidad_invalida[0]` | V31 | V31: `Failed`: DID NOT RAISE ValidationError | 17 |
| CP-121 | `test_fraccionar_cantidad_invalida[41]` | V31 | V31: `Failed`: DID NOT RAISE ValidationError | 17 |
| CP-121 | `test_fraccionar_un_producto_dado_de_baja` | V31 | V31: `Failed`: DID NOT RAISE ValidationError | 17 |
| CP-121 | `test_fraccionar_un_producto_no_fraccionable` | V31 | V31: `Failed`: DID NOT RAISE ValidationError | 13 |
| CP-122 | `test_fraccionar_un_expirable_avisa_a_descuentos[None]` | V31 | V31: `TypeError`: cannot unpack non-iterable NoneType object | 19 |
| CP-122 | `test_fraccionar_un_expirable_avisa_a_descuentos[propuesta0]` | V31 | V31: `TypeError`: cannot unpack non-iterable NoneType object | 19 |
| CP-122 | `test_fraccionar_un_expirable_avisa_a_descuentos[propuesta1]` | V31 | V31: `TypeError`: cannot unpack non-iterable NoneType object | 19 |
| CP-123 | `test_falla_de_descuentos_al_fraccionar` | V31 | V31: `Failed`: DID NOT RAISE RuntimeError | 18 |
| CP-125 | `test_si_la_operacion_falla_no_se_inicia_la_reposicion` | **ninguna de su regla** | V31: `Failed`: DID NOT RAISE RuntimeError | 19 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion[nuevo_stock0-apps.inventario.models.solicitar_carga_de_lotes]` | V25, V27, V38 | V27: `Failed`: DID NOT RAISE RuntimeError | 14 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion[nuevo_stock1-apps.inventario.models.descontar_unidades_de_lotes]` | V25, V27, V38 | V27: `Failed`: DID NOT RAISE RuntimeError | 14 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion_del_fraccionado[anterior0-nuevo0-apps.inventario.models.solicitar_carga_de_lotes]` | V38, V40 | V40: `Failed`: DID NOT RAISE RuntimeError | 15 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion_del_fraccionado[anterior1-nuevo1-apps.inventario.models.descontar_unidades_de_lotes]` | V38, V40 | V40: `Failed`: DID NOT RAISE RuntimeError | 15 |

---

## 4. Resultado por pieza vaciada

| Pieza | Qué se vació | CP que deberían fallar | CP que fallaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|
| V01 | FormulaCalculo: atributos del MR (IVA y ganancia) | CP-05 | CP-06, CP-07, CP-08, CP-09, CP-10, CP-11, CP-12, CP-13, CP-14, CP-21 y 86 CP más (235 casos) | **Fallan otros CP** | CP-06: `ValidationError`: {'iva': ['Este campo no puede ser nulo.'], 'ganancia': ['Este campo no puede ser nulo.']} |
| V02 | FormulaCalculo.save(): validar antes de guardar (D-15, D-60) | CP-11 | CP-11 (7 casos) | Fallan los esperados | CP-11: `IntegrityError`: el nuevo registro para la relación «inventario_formulacalculo» viola la restricción «check» «formula_iva_entre_1_y_99» |
| V03 | FormulaCalculo.obtener_formula() | CP-06, CP-07 | CP-06, CP-07, CP-08, CP-09, CP-10, CP-11, CP-12, CP-13, CP-14, CP-21 y 84 CP más (228 casos) | Fallan los esperados | CP-06: `AttributeError`: 'NoneType' object has no attribute 'pk' |
| V04 | FormulaCalculo.factor | CP-08, CP-34 | CP-08, CP-09, CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-37, CP-38 y 78 CP más (211 casos) | Fallan los esperados | CP-08: `TypeError`: unsupported operand type(s) for *: 'decimal.Decimal' and 'NoneType' |
| V05 | FormulaCalculo.aplicar() | CP-08, CP-09, CP-118 | CP-08, CP-09, CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-37, CP-38 y 78 CP más (211 casos) | Fallan los esperados | CP-08: `AssertionError`: assert None == Decimal('2240.00') |
| V06 | FormulaCalculo.modificar() | CP-10, CP-11, CP-12, CP-116 | CP-10, CP-11, CP-12, CP-114, CP-115, CP-116, CP-117, CP-118 (22 casos) | Fallan los esperados | CP-10: `assert None is <FormulaCalculo: (100% + 21% + 103%) / 100 = 2.24>` |
| V07 | FormulaCalculo.recalcular_precios() | CP-12, CP-13, CP-116, CP-117 | CP-12, CP-13, CP-116, CP-117 (5 casos) | Fallan los esperados | CP-12: `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') |
| V08 | Restricciones de la base de la fórmula (IVA 1-99, ganancia > 0) | CP-14 | CP-14 (3 casos) | Fallan los esperados | CP-14: `Failed`: DID NOT RAISE IntegrityError |
| V09 | Clasificaciones: atributos del MR (nombre, baja, padre) | CP-04, CP-15, CP-23 | CP-04, CP-12, CP-13, CP-15, CP-16, CP-17, CP-18, CP-19, CP-20, CP-21 y 96 CP más (266 casos) | Fallan los esperados | CP-04: `AssertionError`: Categoria.nombre.max_length |
| V10 | Clasificaciones: save() valida antes de guardar | CP-16, CP-17, CP-25, CP-26 | CP-16, CP-17, CP-25, CP-26, CP-28, CP-30 (23 casos) | Fallan los esperados | CP-16: `DataError`: el valor es demasiado largo para el tipo character varying(30) |
| V11 | Clasificaciones: validate_constraints() informa el nombre repetido en nombre (D-37) | CP-17, CP-28, CP-30 | CP-17, CP-28, CP-30 (15 casos) | Fallan los esperados | CP-17: `AssertionError`: assert 'nombre' in {'__all__'} |
| V12 | Clasificaciones: restricciones de nombre único entre activas (D-16, D-23) | CP-17, CP-19, CP-28, CP-30, CP-32 | CP-17, CP-19, CP-28, CP-30, CP-32 (20 casos) | Fallan los esperados | CP-17: `Failed`: DID NOT RAISE ValidationError |
| V13 | Clasificaciones: productos_asignados() | CP-21, CP-22 | CP-18, CP-20, CP-21, CP-22, CP-28, CP-31, CP-95 (22 casos) | Fallan los esperados | CP-21: `AttributeError`: 'NoneType' object has no attribute 'exists' |
| V14 | Clasificaciones: dar_baja() | CP-18, CP-20, CP-21, CP-31, CP-95 | CP-18, CP-20, CP-21, CP-22, CP-28, CP-31, CP-95 (22 casos) | Fallan los esperados | CP-18: `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} |
| V15 | Categoria.clean(): nombre del padre y profundidad máxima | CP-25, CP-26 | CP-25, CP-26 (4 casos) | Fallan los esperados | CP-25: `Failed`: DID NOT RAISE ValidationError |
| V16 | Categoria.subcategorias_activas() | CP-24, CP-31 | CP-18, CP-20, CP-22, CP-24, CP-28, CP-31, CP-95 (7 casos) | Fallan los esperados | CP-24: `TypeError`: 'NoneType' object is not iterable |
| V17 | Producto: atributos del MR | CP-01, CP-39, CP-40, CP-41, CP-42, CP-86 | CP-01, CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37 y 77 CP más (187 casos) | Fallan los esperados | CP-01: `AssertionError`: Producto.cod_producto.max_length |
| V18 | es_entero() (D-60) | CP-11, CP-44, CP-45, CP-47, CP-73 | CP-06, CP-07, CP-08, CP-09, CP-10, CP-11, CP-12, CP-13, CP-14, CP-21 y 86 CP más (235 casos) | Fallan los esperados | CP-11: preparación: `ValidationError`: {'iva': ['Debe ser un número entero.'], 'ganancia': ['Debe ser un número entero.']} |
| V19 | Validador del código alfanumérico (CU-01 paso 6, D-21) | CP-39, CP-58 | CP-39, CP-58 (9 casos) | Fallan los esperados | CP-39: `Failed`: DID NOT RAISE ValidationError |
| V20 | Restricción de la base: stock no negativo | CP-85 | CP-85 (1 caso) | Fallan los esperados | CP-85: `Failed`: DID NOT RAISE IntegrityError |
| V21 | Producto.clean(): stock entero según la medición (D-20) | CP-45, CP-78, CP-84 | CP-45, CP-67, CP-75, CP-78, CP-84 (6 casos) | Fallan los esperados | CP-45: `Failed`: DID NOT RAISE ValidationError |
| V22 | Producto.asignar_tipo_producto() | CP-33, CP-53 | CP-33, CP-53 (2 casos) | Fallan los esperados | CP-33: `AssertionError`: assert '' == 'Empaquetado' |
| V23 | ProductoEmpaquetado: atributos del MR | CP-02, CP-37, CP-43, CP-44, CP-46, CP-47 | CP-02, CP-37, CP-43, CP-44, CP-46, CP-67 (13 casos) | Fallan algunos esperados | CP-02: `AssertionError`: ProductoEmpaquetado.precio_compra.max_digits |
| V24 | Restricciones de la base del empaquetado (precio, contenido, reposición) | CP-85 | CP-85 (3 casos) | Fallan los esperados | CP-85: `Failed`: DID NOT RAISE IntegrityError |
| V25 | ProductoEmpaquetado.save() | CP-34, CP-44, CP-47, CP-48, CP-62, CP-63, CP-96, CP-103, CP-104, CP-126 | CP-12, CP-13, CP-33, CP-34, CP-38, CP-39, CP-40, CP-41, CP-42, CP-43 y 27 CP más (84 casos) | Fallan los esperados | CP-34: `AssertionError`: assert Decimal('0.00') == Decimal('2240.00') |
| V26 | ProductoEmpaquetado.crear() | CP-33, CP-34, CP-35, CP-36, CP-37, CP-38, CP-39, CP-40, CP-41, CP-42, CP-43, CP-44, CP-45, CP-46, CP-47, CP-48, CP-50, CP-55, CP-100, CP-102, CP-113, CP-114 | CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37, CP-38 y 76 CP más (209 casos) | Fallan algunos esperados | CP-33: `AttributeError`: 'NoneType' object has no attribute 'refresh_from_db' |
| V27 | ProductoEmpaquetado.modificar() | CP-61, CP-62, CP-63, CP-64, CP-65, CP-66, CP-67, CP-115, CP-126 | CP-61, CP-62, CP-63, CP-65, CP-66, CP-67, CP-103, CP-104, CP-115, CP-126 (25 casos) | Fallan algunos esperados | CP-61: `AssertionError`: nombre |
| V28 | ProductoEmpaquetado.modificar_umbral() | CP-68, CP-69 | CP-68, CP-69 (5 casos) | Fallan los esperados | CP-68: `assert None == <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>` |
| V29 | ProductoEmpaquetado.unidades_al_fraccionar() | CP-70, CP-71 | CP-70, CP-71, CP-72, CP-96, CP-97, CP-99, CP-105, CP-120, CP-121, CP-122 y 2 CP más (16 casos) | Fallan los esperados | CP-70: `AssertionError`: assert None == Decimal('200') |
| V30 | ProductoEmpaquetado.descontar_stock() | CP-72, CP-73 | CP-72, CP-73, CP-96, CP-97, CP-99, CP-105, CP-120, CP-121, CP-122, CP-123 y 1 CP más (20 casos) | Fallan los esperados | CP-72: `AssertionError`: assert None == Decimal('3500') |
| V31 | ProductoEmpaquetado.fraccionar() | CP-96, CP-99, CP-120, CP-121, CP-122, CP-123 | CP-96, CP-99, CP-120, CP-121, CP-122, CP-123, CP-125 (12 casos) | Fallan los esperados | CP-96: `AssertionError`: Expected 'iniciar_reposicion_automatica' to be called once. Called 0 times. |
| V32 | ProductoEmpaquetado.clean(): contenido entero y precio de venta máximo (D-59) | CP-43, CP-46, CP-114, CP-115 | CP-43, CP-114, CP-115, CP-116 (4 casos) | Fallan algunos esperados | CP-43: `Failed`: DID NOT RAISE ValidationError |
| V33 | ProductoEmpaquetado.calcular_precio_venta() | CP-34, CP-35, CP-36, CP-62 | CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37, CP-38 y 77 CP más (207 casos) | Fallan los esperados | CP-35: `IntegrityError`: el valor nulo en la columna «precio_venta» de la relación «inventario_producto» viola la restricción “not-null” |
| V34 | ProductoEmpaquetado.calcular_estado_stock() | CP-48, CP-49, CP-66, CP-68 | CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37, CP-39 y 76 CP más (178 casos) | Fallan los esperados | CP-48: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” |
| V35 | ProductoEmpaquetado.propagar_al_fraccionado() | CP-63 | CP-12, CP-63, CP-65, CP-117 (4 casos) | Fallan los esperados | CP-63: `assert <Marca: Bahco> == <Marca: Fischer>` |
| V36 | ProductoEmpaquetado.dar_baja() | CP-81, CP-82, CP-88, CP-89, CP-90, CP-91, CP-92, CP-93, CP-94 | CP-22, CP-81, CP-82, CP-88, CP-89, CP-90, CP-91, CP-92, CP-93, CP-94 y 2 CP más (19 casos) | Fallan los esperados | CP-81: `assert False is True` |
| V37 | ProductoFraccionado: atributos del MR (paquete de origen) | CP-03, CP-60 | CP-03, CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37 y 77 CP más (179 casos) | Fallan los esperados | CP-03: `AssertionError`: ProductoFraccionado.producto_origen.one_to_one |
| V38 | ProductoFraccionado.save() | CP-53, CP-54, CP-74, CP-103, CP-104, CP-126 | CP-12, CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-56, CP-57, CP-58 y 39 CP más (88 casos) | Fallan los esperados | CP-53: preparación: `IntegrityError`: el valor nulo en la columna «modelo_id» de la relación «inventario_producto» viola la restricción “not-null” |
| V39 | ProductoFraccionado.crear() | CP-50, CP-51, CP-53, CP-56, CP-57, CP-58, CP-59 | CP-12, CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-56, CP-57, CP-58 y 33 CP más (70 casos) | Fallan los esperados | CP-50: `RelatedObjectDoesNotExist`: ProductoEmpaquetado has no producto_fraccionado.. Did you mean: 'productofraccionado'? |
| V40 | ProductoFraccionado.modificar() | CP-76, CP-77, CP-78, CP-126 | CP-64, CP-76, CP-77, CP-78, CP-103, CP-104, CP-126 (14 casos) | Fallan los esperados | CP-76: `AssertionError`: assert 'Caja de clav...as - a granel' == 'Clavos sueltos 2 pulgadas' |
| V41 | ProductoFraccionado.aumentar_stock() | CP-74, CP-75 | CP-74, CP-75, CP-99, CP-120, CP-122 (12 casos) | Fallan los esperados | CP-74: `assert None is <ProductoFraccionado: CLV001F — Caja de clavos 2 pulgadas - a granel>` |
| V42 | ProductoFraccionado.admite_stock_decimal(): por peso admite decimales (D-20) | CP-75, CP-78 | CP-75, CP-78 (2 casos) | Fallan los esperados | CP-75: `ValidationError`: {'cant_stock': ['La cantidad en stock debe ser un número entero.']} |
| V43 | ProductoFraccionado.calcular_estado_stock() | CP-53, CP-80 | CP-12, CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-59, CP-60, CP-63 y 36 CP más (83 casos) | Fallan los esperados | CP-80: `IntegrityError`: el valor nulo en la columna «estado_stock» de la relación «inventario_producto» viola la restricción “not-null” |
| V44 | ProductoFraccionado.sincronizar_con_origen() | CP-52, CP-63, CP-79 | CP-12, CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-59, CP-60, CP-63 y 36 CP más (83 casos) | Fallan los esperados | CP-52: `ValidationError`: {'modelo': ['Este campo no puede ser nulo.'], 'marca': ['Este campo no puede ser nulo.'], 'categoria': ['Este campo no puede ser nulo.'], 't… |
| V45 | ProductoFraccionado.dividir_por_contenido() | CP-54, CP-119 | CP-12, CP-54, CP-63, CP-65, CP-79, CP-117, CP-119 (7 casos) | Fallan los esperados | CP-54: `AssertionError`: assert Decimal('0.00') == Decimal('22.40') |
| V46 | ProductoFraccionado.calcular_precio_venta() | CP-54, CP-63, CP-79 | CP-12, CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-59, CP-60, CP-63 y 36 CP más (83 casos) | Fallan los esperados | CP-54: preparación: `IntegrityError`: el valor nulo en la columna «precio_venta» de la relación «inventario_producto» viola la restricción “not-null” |
| V47 | ProductoFraccionado.clean(): origen fraccionable y medición heredada | CP-78 | — (0 casos) | **Ningún caso falla** | — |
| V48 | ProductoFraccionado.dar_baja() | CP-81, CP-83, CP-94 | CP-81, CP-83, CP-92, CP-94 (4 casos) | Fallan los esperados | CP-81: `assert False is True` |
| V49 | Datos obligatorios del MR (NOT NULL): producto, contenido, IVA y ganancia | CP-01, CP-05, CP-38, CP-87 | CP-01, CP-02, CP-05, CP-11, CP-38, CP-39, CP-42, CP-56, CP-67, CP-77 y 1 CP más (25 casos) | Fallan los esperados | CP-01: `AssertionError`: Producto.cod_producto.null |

---

## 5. Análisis

### 5.1 Casos que pasan aunque se vacíe su regla

Son los 16 casos que verifican que algo **no** ocurra o que algo **esté permitido**. Vaciar una pieza nunca hace que el sistema haga algo de más, así que estos casos pasan con cualquier pieza vacía. En TDD real también pasaban en la fase roja. Su evidencia de que detectan su regla es la verificación por mutación, que en lugar de quitar la regla la invierte o la amplía:

| CP | Qué verifica | Mutación que lo hace fallar ([Pruebas_Mutacion_Inventario_2](Pruebas_Mutacion_Inventario_2.md)) |
|---|---|---|
| CP-27, CP-29 | Se permite repetir el nombre de una subcategoría fuera de su rama. | M34: la unicidad de las raíces se aplica a todas las categorías. |
| CP-55 | Un paquete no fraccionable no crea fraccionado. | M71: `crear()` siempre crea el fraccionado. |
| CP-64 | Modificar el paquete no altera los datos propios del fraccionado. | N27: la propagación pisa el nombre del fraccionado. |
| CP-97 | Fraccionar sin quedar bajo el umbral no inicia la reposición. | N75 (igual al umbral cuenta como bajo) y N93 (cualquier disminución la inicia). |
| CP-98 | El alta, el umbral, el stock a mano y la fórmula no inician la reposición. | N71, N72 y N76. |
| CP-101 | El alta de un no expirable no pide descuento. | M75: se pide el descuento aunque no sea expirable. |
| CP-105 | Varias operaciones no ajustan los lotes por esta vía. | N78 a N82. |
| CP-125 | Si la operación falla, no se inicia la reposición. | N73: aviso inmediato, sin esperar la confirmación. |

### 5.2 Piezas que no hacen fallar ningún caso

**V47: `ProductoFraccionado.clean()`.** Hace dos cosas:
- **Controla que el paquete de origen sea fraccionable.** Ningún caso lo prueba: `crear()` solo crea el fraccionado de un paquete fraccionable, así que el control nunca se activa en las pruebas.
- **Sincroniza la medición antes de validar el stock.** `save()` ya sincroniza antes de validar, así que, sin esta parte, el resultado es el mismo.

**Hallazgo:** el control "el paquete de origen debe ser fraccionable" no tiene ningún caso de prueba. Tampoco lo cubría la verificación por mutación. Si se quitara, ninguna prueba lo notaría. El autor decidió no tenerlo en cuenta por ahora (16/10/2026).

### 5.3 Ejemplos: así habría fallado cada prueba al empezar el módulo

| Caso | Pieza vacía | Error obtenido |
|---|---|---|
| CP-38 (alta sin un dato obligatorio) | V26: `crear()` | `DID NOT RAISE ValidationError` |
| CP-49 (cálculo del estado de stock) | V34: `calcular_estado_stock()` | Error de preparación: `IntegrityError` (valor nulo en `estado_stock`): sin el cálculo, ni siquiera se puede registrar el producto de la prueba |
| CP-08 (cálculo del precio de venta) | V05: `aplicar()` | `assert None == Decimal('2240.00')` |
| CP-17 (nombre repetido entre activas) | V11: `validate_constraints()` | `assert 'nombre' in {{'__all__'}}` |
| CP-120 (fraccionar) | V31: `fraccionar()` | `assert None == (…)` |
| CP-05 (atributos de la fórmula) | V49: datos obligatorios | `AssertionError: FormulaCalculo.iva.null` |

Algunas fallas propias ocurren en la preparación de la prueba (por ejemplo, con `crear()` o `calcular_estado_stock()` vacías no se puede registrar el producto de la prueba): también eran así en la fase roja original. Los errores exactos de cada caso están en la sección 3.

---

## 6. Conclusión

- **276 de los 292 casos fallan cuando se vacía la pieza de su regla**, con el error que corresponde a lo que verifican: exactamente lo que habría mostrado la fase roja si el modelo se hubiera escrito desde cero con TDD.
- **Los 16 restantes verifican que algo no ocurra o que esté permitido**: también pasaban en la fase roja original, y su evidencia es la verificación por mutación (sección 5.1). Con las dos verificaciones juntas, **los 292 casos tienen evidencia de que detectan su regla**.
- **Hallazgo:** el control de `ProductoFraccionado.clean()` que exige un paquete de origen fraccionable no tiene caso de prueba (sección 5.2). El autor decidió no tenerlo en cuenta por ahora.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja2/vaciados.py` (catálogo y ajustes), `roja2/ejecutar.py` (ejecutor), `roja2/res_VNN.xml` (resultado de cada pieza) y `roja2/resultados.json`.
