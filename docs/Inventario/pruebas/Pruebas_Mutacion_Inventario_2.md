# Pruebas: verificación por mutación, Inventario, ejecución 2

| | |
|---|---|
| **Fecha** | 15/10/2026 |
| **Nombre anterior** | `Pruebas_FRoja_Inventario_2.md` (renombrado el 16/10/2026) |
| **Módulo** | Gestión de inventario (modelos) |
| **Pruebas** | `apps/inventario/tests/test_models.py`: los 290 casos (118 CP) que pasan en la [fase verde 17](Pruebas_FVerde_Inventario_17.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_1.md](Pruebas_Mutacion_Inventario_1.md) (11/10/2026, 155 casos) |
| **Pedido por** | Autor del proyecto (15/10/2026) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

**Por qué se hace.** En la fase roja, cada prueba debe fallar **por el error que verifica**, no porque falte una operación. Muchas pruebas del modelo de inventario fallaron primero por motivos generales: la operación todavía no existía, faltaba importar una función de otro módulo, etc. Ese rojo no demuestra que cada prueba detecte la regla que dice verificar. Este documento lo comprueba para **todos** los casos del modelo, ya implementado: se rompe cada regla, una por vez, y se registra qué casos fallan y con qué error.

**Método: pruebas de mutación** (el mismo de [Pruebas_Mutacion_Inventario_1](Pruebas_Mutacion_Inventario_1.md)).
1. **Copia aislada.** Se copió el proyecto al área temporal de trabajo, sin `venv`, `.git` ni `docs`. La copia usa su propia base de prueba (`test_gamagestion_mutacion`).
2. **Línea base.** Con `--no-migrations` (la base de prueba se arma desde el modelo, así que también las restricciones de la base reflejan cada mutación), la copia da el mismo resultado que el proyecto: **290 pasan y 12 se omiten**.
3. **Catálogo.** Cada **mutación** altera **una sola regla** de `apps/inventario/models.py` en la copia: quita un control, invierte una comparación, cambia un valor, saca una llamada a otro módulo, una transacción o la recarga del objeto ante un error, etc. Cada una indica qué CP deberían detectarla según el documento de pruebas.
   - **M01 a M102:** el catálogo de la verificación anterior. Se corrigieron 4 mutaciones cuyo texto ya no existía en el código (M59, M67, M86 y M91), y se actualizaron los CP esperados de las que antes figuraban como "pendientes".
   - **N01 a N93:** nuevas, para todo lo implementado después (IMPL-012 a IMPL-028). Cubren:
     - modificar la fórmula y el recálculo de precios;
     - el redondeo comercial;
     - el error de nombre repetido en `nombre`;
     - el máximo del precio de venta;
     - modificar el empaquetado, el umbral y el fraccionado;
     - unidades, descontar y aumentar stock;
     - fraccionar;
     - la reposición automática;
     - los lotes al cambiar el stock.
   - **N89 a N93:** complementarias. Se agregaron al cruzar los resultados: algunos casos solo fallaban con mutaciones de otras reglas.
4. **Ejecución.** Para cada mutación se corrieron todas las pruebas del modelo y se registró qué casos que pasaban **pasaron a fallar**, contando tanto las fallas como los errores de preparación. Después se restauró el archivo original de la copia.
5. **Cruce.** Para cada caso se buscó al menos una mutación **de su propia regla** (una que lo tenga entre sus CP esperados) que lo haga fallar, y se registró el error.

**Ajustes de las listas de CP esperados.** Algunos CP no existían o no se habían previsto cuando se armaron las mutaciones del catálogo anterior, pero verifican la misma regla. Por ejemplo, CP-49 (cálculo del estado) para M59 y M60, o CP-67 (modificar sin un dato obligatorio) para M09. Se agregaron a la lista. Al revés, se quitaron 5 expectativas que no correspondían: el caso vuelve a leer de la base antes de comparar, o el error ocurre antes de modificar el objeto. En esos 5 casos, otro CP de la misma lista detecta la mutación.

**Cómo se lee el resultado.**
- **Caso verificado:** falló con al menos una mutación de su propia regla, con el error que corresponde a lo que verifica.
- **Mutación no detectada:** ninguna prueba la notó. O la regla no tiene una prueba capaz de detectar ese error, o la mutación no cambia el comportamiento (mutación **equivalente**).

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_models.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Mutaciones ejecutadas | **195** (102 del catálogo anterior + 93 nuevas) |
| Detectadas por al menos una prueba | **189** |
| No detectadas | **6** (2 equivalentes, 2 protecciones ya conocidas, 2 hallazgos: sección 6) |
| Casos verificados (los que pasan) | **290** (118 CP) |
| Casos que fallan con una mutación de su propia regla | **290** |
| Casos que solo fallan con mutaciones de otras reglas | **0** |
| Casos que no fallan con ninguna mutación | **0** |
| Casos omitidos (no ejecutables) | **12** (9 CP de integración, sección 5) |

---

## 3. Resultado por caso de prueba

Cada uno de los 290 casos que pasan, con las mutaciones **de su propia regla** que lo hicieron fallar y el error que dio una de ellas. La última columna cuenta las mutaciones de otras reglas que también lo hicieron fallar (por ejemplo, las que rompen la preparación de muchas pruebas).

| CP | Caso | Mutaciones de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-01 | `test_atributos_de_producto` | M01, M02, M03, M04, M05, M06, M09, M37 | M01: `AssertionError`: Producto.cod_producto.max_length | 1 |
| CP-02 | `test_atributos_de_producto_empaquetado` | M07, M08 | M07: `AssertionError`: ProductoEmpaquetado.precio_compra.max_digits | 2 |
| CP-03 | `test_atributos_de_producto_fraccionado` | M10, M11 | M11: `Failed`: DID NOT RAISE FieldDoesNotExist | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Categoria]` | M12, M14, M15 | M12: `AssertionError`: Categoria.nombre.max_length | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Marca]` | M12, M14 | M12: `AssertionError`: Marca.nombre.max_length | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Modelo]` | M12, M14 | M12: `AssertionError`: Modelo.nombre.max_length | 0 |
| CP-04 | `test_atributos_de_las_clasificaciones[Tamano]` | M12, M14 | M12: `AssertionError`: Tamano.nombre.max_length | 0 |
| CP-05 | `test_atributos_de_la_formula` | M16 | M16: `AssertionError`: FormulaCalculo.iva.null | 0 |
| CP-06 | `test_vigente_devuelve_siempre_la_misma_formula` | M17 | M17: `assert 1 == 2` | 0 |
| CP-07 | `test_valores_por_defecto` | M18, M19 | M18: `assert 22 == 21` | 0 |
| CP-08 | `test_aplicar_calcula_el_precio_de_venta[precio_compra0-esperado0]` | M22 | M22: `AssertionError`: assert Decimal('1240.00') == Decimal('2240.00') | 2 |
| CP-08 | `test_aplicar_calcula_el_precio_de_venta[precio_compra1-esperado1]` | M22 | M22: `AssertionError`: assert Decimal('1.24') == Decimal('2.24') | 2 |
| CP-08 | `test_aplicar_calcula_el_precio_de_venta[precio_compra2-esperado2]` | M22 | M22: `AssertionError`: assert Decimal('310.62') == Decimal('561.12') | 2 |
| CP-09 | `test_aplicar_redondea_a_dos_decimales` | M91, N13 | N13: `AssertionError`: assert Decimal('0.73') == Decimal('0.74') | 2 |
| CP-10 | `test_modificar_con_valores_validos[1-1]` | N01, N05, N11 | N05: `assert None is <FormulaCalculo: (100% + 1% + 1%) / 100 = 1.02>` | 0 |
| CP-10 | `test_modificar_con_valores_validos[10-40]` | N01, N05 | N05: `assert None is <FormulaCalculo: (100% + 10% + 40%) / 100 = 1.5>` | 0 |
| CP-10 | `test_modificar_con_valores_validos[21-500]` | N01, N05 | N05: `assert None is <FormulaCalculo: (100% + 21% + 500%) / 100 = 6.21>` | 0 |
| CP-10 | `test_modificar_con_valores_validos[99-1]` | N01, N05, N11 | N05: `assert None is <FormulaCalculo: (100% + 99% + 1%) / 100 = 2>` | 0 |
| CP-11 | `test_modificar_con_valores_invalidos[0-50-iva]` | N03 | N03: `assert (0, 50) == (21, 103)` | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[10.5-50-iva]` | N03, N08 | N08: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[100-50-iva]` | N03, N09 | N09: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[21-0-ganancia]` | N03, N10 | N10: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[21-7.5-ganancia]` | N03, N08 | N08: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[21-None-ganancia]` | N03 | N03: `assert (21, None) == (21, 103)` | 3 |
| CP-11 | `test_modificar_con_valores_invalidos[None-50-iva]` | N03 | N03: `assert (None, 50) == (21, 103)` | 3 |
| CP-12 | `test_modificar_recalcula_los_precios_de_todos_los_productos` | N02, N89 | N02: `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') | 16 |
| CP-13 | `test_recalcular_precios_omite_productos_con_precio_de_compra_cero` | N89 | N89: `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') | 12 |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[ganancia-0]` | M21 | M21: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[iva-0]` | M20 | M20: `Failed`: DID NOT RAISE IntegrityError | 0 |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[iva-100]` | M20 | M20: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Categoria]` | M14 | M14: `assert True is False` | 1 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Marca]` | M14 | M14: `assert True is False` | 0 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Modelo]` | M14 | M14: `assert True is False` | 0 |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Tamano]` | M14 | M14: `assert True is False` | 0 |
| CP-16 | `test_largo_del_nombre[Categoria]` | M12, M13 | M13: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-16 | `test_largo_del_nombre[Marca]` | M12, M13 | M13: `Failed`: DID NOT RAISE ValidationError | 0 |
| CP-16 | `test_largo_del_nombre[Modelo]` | M12, M13 | M13: `Failed`: DID NOT RAISE ValidationError | 0 |
| CP-16 | `test_largo_del_nombre[Tamano]` | M12, M13 | M13: `Failed`: DID NOT RAISE ValidationError | 0 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Categoria]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 3 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Marca]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Modelo]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-17 | `test_nombre_repetido_entre_activas[PINTURAS-Tamano]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Categoria]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Marca]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Modelo]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[Pinturas-Tamano]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 1 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Categoria]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 3 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Marca]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Modelo]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-17 | `test_nombre_repetido_entre_activas[pinturas-Tamano]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Categoria]` | M23, M25 | M23: `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} | 2 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Marca]` | M23, M25 | M23: `ValidationError`: {'nombre': ['Ya existe una marca con ese nombre.']} | 1 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Modelo]` | M23, M25 | M23: `ValidationError`: {'nombre': ['Ya existe un modelo con ese nombre.']} | 1 |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Tamano]` | M23, M25 | M23: `ValidationError`: {'nombre': ['Ya existe un tamaño con ese nombre.']} | 1 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Categoria]` | M24 | M24: `Failed`: DID NOT RAISE IntegrityError | 2 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Marca]` | M24 | M24: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Modelo]` | M24 | M24: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Tamano]` | M24 | M24: `Failed`: DID NOT RAISE IntegrityError | 1 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Categoria]` | M25 | M25: `assert False is True` | 2 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Marca]` | M25 | M25: `assert False is True` | 1 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Modelo]` | M25 | M25: `assert False is True` | 1 |
| CP-20 | `test_dar_baja_sin_productos_asignados[Tamano]` | M25 | M25: `assert False is True` | 1 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[categoria]` | M26 | M26: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[marca]` | M26 | M26: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[modelo]` | M26 | M26: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[tamano]` | M26 | M26: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[categoria]` | M25, M27, M77 | M27: `assert <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>]` | 9 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[marca]` | M25, M27, M77 | M27: `assert <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>]` | 9 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[modelo]` | M25, M27, M77 | M27: `assert <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>]` | 9 |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[tamano]` | M25, M27, M77 | M27: `assert <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>]` | 9 |
| CP-23 | `test_crear_sin_padre_es_categoria_raiz` | M15 | M15: `RelatedObjectDoesNotExist`: Categoria has no padre. | 0 |
| CP-24 | `test_crear_con_padre_es_subcategoria` | M29 | M29: `assert [] == [<Categoria: Manuales>]` | 2 |
| CP-25 | `test_profundidad_maxima` | M33 | M33: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[HERRAMIENTAS]` | M31, M32 | M32: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[Herramientas]` | M31 | M31: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[herramientas]` | M31, M32 | M32: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-27 | `test_subcategoria_puede_llamarse_como_otra_categoria_raiz` | M34 | M34: `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} | 1 |
| CP-28 | `test_subcategorias_hermanas_no_repiten_nombre` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 4 |
| CP-29 | `test_subcategorias_de_padres_distintos_pueden_repetir_nombre` | M34 | M34: `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} | 1 |
| CP-30 | `test_categorias_raiz_no_repiten_nombre[Herramientas]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 2 |
| CP-30 | `test_categorias_raiz_no_repiten_nombre[herramientas]` | N15 | N15: `AssertionError`: assert 'nombre' in {'__all__'} | 3 |
| CP-31 | `test_dar_baja_con_subcategorias` | M25, M29, M30 | M30: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-32 | `test_la_base_rechaza_subcategorias_hermanas_repetidas` | M24 | M24: `Failed`: DID NOT RAISE IntegrityError | 2 |
| CP-33 | `test_alta_registra_los_datos_ingresados` | M04, M39, M41, M58 | M41: `AssertionError`: assert 'empaquetado' == 'Empaquetado' | 5 |
| CP-34 | `test_alta_calcula_el_precio_de_venta` | M18, M19, M22, N30 | N30: `AssertionError`: assert Decimal('0.00') == Decimal('2240.00') | 6 |
| CP-35 | `test_alta_sin_precio_de_compra` | M57, N91 | M57: `AssertionError`: assert Decimal('1.00') == Decimal('0') | 6 |
| CP-36 | `test_precio_de_compra_cero_da_precio_de_venta_cero` | N91 | N91: `AssertionError`: assert Decimal('0.01') == Decimal('0') | 7 |
| CP-37 | `test_valores_por_defecto_de_los_datos_opcionales` | M53, M54, M55, M56 | M53: `ValidationError`: {'cant_stock': ['Este campo no puede ser nulo.'], 'umbral_minimo': ['Este campo no puede ser nulo.'], 'cant_reposicion': ['Este campo no puede ser nul… | 9 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[cant_paquete]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[categoria]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[cod_producto]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[marca]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[modelo]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[nombre]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[tamano]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-38 | `test_alta_sin_un_dato_obligatorio[tipo_medicion]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-39 | `test_formato_del_codigo[ TOR001-False]` | M35 | M35: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-39 | `test_formato_del_codigo[-False]` | M36 | M36: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-39 | `test_formato_del_codigo[7791234567890-True]` | M94 | M94: `ValidationError`: {'cod_producto': ['mutación']} | 5 |
| CP-39 | `test_formato_del_codigo[TOR 001-False]` | M35 | M35: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-39 | `test_formato_del_codigo[TOR#01-False]` | M35 | M35: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-39 | `test_formato_del_codigo[TOR-001-False]` | M35 | M35: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-39 | `test_formato_del_codigo[TOR.01-False]` | M35 | M35: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-39 | `test_formato_del_codigo[TOR001-F-False]` | M35 | M35: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-39 | `test_formato_del_codigo[TOR001-True]` | M94 | M94: `ValidationError`: {'cod_producto': ['mutación']} | 5 |
| CP-39 | `test_formato_del_codigo[a1-True]` | M94 | M94: `ValidationError`: {'cod_producto': ['mutación']} | 5 |
| CP-40 | `test_codigo_repetido[CLV001F]` | M37 | M37: `Failed`: DID NOT RAISE ValidationError | 6 |
| CP-40 | `test_codigo_repetido[CLV001]` | M37 | M37: `Failed`: DID NOT RAISE ValidationError | 5 |
| CP-41 | `test_largo_del_nombre` | M02 | M02: `Failed`: DID NOT RAISE ValidationError | 6 |
| CP-42 | `test_tipo_de_medicion[-False]` | M102 | M102: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-42 | `test_tipo_de_medicion[Litros-False]` | M38 | M38: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-42 | `test_tipo_de_medicion[Peso-True]` | M39 | M39: `ValidationError`: {'tipo_medicion': ["El valor 'Peso' no es una opción válida."]} | 5 |
| CP-42 | `test_tipo_de_medicion[Unidades-True]` | M39 | M39: `ValidationError`: {'tipo_medicion': ["El valor 'Unidades' no es una opción válida."]} | 5 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido5-True]` | M95 | M95: `ValidationError`: {'cant_paquete': ['mutación']} | 6 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido6-True]` | M95 | M95: `ValidationError`: {'cant_paquete': ['mutación']} | 6 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido7-False]` | M08 | M08: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-43 | `test_contenido_del_paquete[Peso-contenido8-False]` | M43, M100 | M43: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido0-True]` | M95 | M95: `ValidationError`: {'cant_paquete': ['mutación']} | 6 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido1-True]` | M95 | M95: `ValidationError`: {'cant_paquete': ['mutación']} | 6 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido2-False]` | M44 | M44: `Failed`: DID NOT RAISE ValidationError | 3 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido3-False]` | M43, M100 | M43: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido4-False]` | M100 | M100: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-44 | `test_cantidad_de_reposicion[-5-False]` | M58 | M58: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-44 | `test_cantidad_de_reposicion[0-False]` | M45, M58 | M45: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-44 | `test_cantidad_de_reposicion[1-True]` | M58 | M58: `AssertionError`: assert 50 == 1 | 6 |
| CP-44 | `test_cantidad_de_reposicion[2.5-False]` | M46, M58 | M46: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-44 | `test_cantidad_de_reposicion[50-True]` | M96 | M96: `ValidationError`: {'cant_reposicion': ['mutación']} | 6 |
| CP-45 | `test_cantidad_en_stock[Peso-stock4-True]` | M97 | M97: `ValidationError`: {'cant_stock': ['mutación']} | 6 |
| CP-45 | `test_cantidad_en_stock[Peso-stock5-False]` | M48, M49 | M49: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock0-True]` | M97 | M97: `ValidationError`: {'cant_stock': ['mutación']} | 6 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock1-True]` | M97 | M97: `ValidationError`: {'cant_stock': ['mutación']} | 6 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock2-False]` | M47 | M47: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-45 | `test_cantidad_en_stock[Unidades-stock3-False]` | M48, M49 | M49: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-46 | `test_precio_de_compra[precio0-True]` | M98 | M98: `ValidationError`: {'precio_compra': ['mutación']} | 6 |
| CP-46 | `test_precio_de_compra[precio1-True]` | M98 | M98: `ValidationError`: {'precio_compra': ['mutación']} | 6 |
| CP-46 | `test_precio_de_compra[precio2-True]` | M52, M101 | M52: `ValidationError`: {'precio_compra': ['Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).']} | 7 |
| CP-46 | `test_precio_de_compra[precio3-False]` | M50 | M50: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-46 | `test_precio_de_compra[precio4-False]` | M101 | M101: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-46 | `test_precio_de_compra[precio5-False]` | M07 | M07: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-47 | `test_umbral_minimo[-1-False]` | M51 | M51: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-47 | `test_umbral_minimo[0-True]` | M99 | M99: `ValidationError`: {'umbral_minimo': ['mutación']} | 6 |
| CP-47 | `test_umbral_minimo[2.5-False]` | M46 | M46: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-47 | `test_umbral_minimo[30-True]` | M99 | M99: `ValidationError`: {'umbral_minimo': ['mutación']} | 6 |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock0-10-Stock ideal]` | M40, M60, N29, N70 | N70: `AssertionError`: assert 'Stock bajo' == 'Stock ideal' | 6 |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock1-10-Stock bajo]` | M40, M60, N29 | N29: `AssertionError`: assert 'Sin stock' == 'Stock bajo' | 6 |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock2-10-Sin stock]` | M40, M59 | M59: `AssertionError`: assert 'Stock bajo' == 'Sin stock' | 7 |
| CP-49 | `test_calcular_estado_stock[stock0-30-Stock ideal]` | M60, N70 | N70: `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' | 7 |
| CP-49 | `test_calcular_estado_stock[stock1-30-Stock ideal]` | M61, N70 | M61: `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' | 7 |
| CP-49 | `test_calcular_estado_stock[stock2-30-Stock bajo]` | M60 | M60: `AssertionError`: assert Producto.Esta...ck.STOCK_IDEAL == 'Stock bajo' | 7 |
| CP-49 | `test_calcular_estado_stock[stock3-30-Stock bajo]` | M60 | M60: `AssertionError`: assert Producto.Esta...ck.STOCK_IDEAL == 'Stock bajo' | 7 |
| CP-49 | `test_calcular_estado_stock[stock4-30-Sin stock]` | M59 | M59: `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Sin stock' | 7 |
| CP-49 | `test_calcular_estado_stock[stock5-0-Sin stock]` | M59 | M59: `AssertionError`: assert Producto.Esta...ck.STOCK_IDEAL == 'Sin stock' | 7 |
| CP-49 | `test_calcular_estado_stock[stock6-0-Stock ideal]` | M60, N70 | N70: `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' | 7 |
| CP-50 | `test_paquete_fraccionable_crea_su_fraccionado` | M72 | M72: `RelatedObjectDoesNotExist`: ProductoEmpaquetado has no producto_fraccionado.. Did you mean: 'productofraccionado'? | 5 |
| CP-51 | `test_nombre_y_codigo_del_fraccionado` | M63 | M63: `AssertionError`: assert 'Caja de clav...adas a granel' == 'Caja de clav...as - a granel' | 6 |
| CP-52 | `test_hereda_los_datos_del_paquete[paquete_expirable]` | M65, M66 | M66: `AssertionError`: es_expirable | 6 |
| CP-52 | `test_hereda_los_datos_del_paquete[paquete_fraccionable]` | M65 | M65: `ValidationError`: {'marca': ['Este campo no puede ser nulo.']} | 5 |
| CP-53 | `test_estado_inicial_del_fraccionado` | M04, M40, M41, M42, M64, M67 | M42: `AssertionError`: assert 'Empaquetado' == 'Fraccionado' | 6 |
| CP-54 | `test_precio_del_fraccionado` | M22, M62 | M62: `AssertionError`: assert Decimal('10.00') == Decimal('22.40') | 12 |
| CP-55 | `test_paquete_no_fraccionable_no_crea_fraccionado` | M71 | M71: error de preparación: `ValidationError`: {'producto_origen': ['El paquete de origen debe estar marcado como fraccionable.'], 'cod_fraccionable': ['Este campo no puede ser nulo.']} | 5 |
| CP-56 | `test_fraccionable_sin_codigo_del_fraccionado` | M69, M70 | M70: `assert not True` | 7 |
| CP-57 | `test_codigo_del_fraccionado_repetido` | M37, M69, M70 | M70: `AssertionError`: assert not True | 7 |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV 001F]` | M35, M69 | M69: `AssertionError`: assert 'cod_fraccionable' in {'cod_producto'} | 5 |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV#1]` | M35, M69 | M69: `AssertionError`: assert 'cod_fraccionable' in {'cod_producto'} | 5 |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV-001F]` | M35, M69 | M69: `AssertionError`: assert 'cod_fraccionable' in {'cod_producto'} | 5 |
| CP-59 | `test_nombre_compuesto_de_cien_caracteres` | M63 | M63: `AssertionError`: assert 98 == 100 | 7 |
| CP-60 | `test_la_base_rechaza_dos_fraccionados_del_mismo_paquete` | M10 | M10: error de preparación: `AttributeError`: 'RelatedManager' object has no attribute 'sincronizar_con_origen' | 7 |
| CP-61 | `test_modifica_los_datos_permitidos` | N20, N21, N22, N23, N24 | N21: `AssertionError`: marca | 8 |
| CP-62 | `test_recalcula_el_precio_de_venta` | N22, N30 | N22: `AssertionError`: assert Decimal('2240.00') == Decimal('4480.00') | 10 |
| CP-63 | `test_propaga_los_cambios_al_fraccionado` | N21, N26, N64 | N21: `assert <Marca: Bahco> == <Marca: Fischer>` | 13 |
| CP-64 | `test_no_altera_los_datos_propios_del_fraccionado` | N27, N28 | N27: `AssertionError`: assert 'Caja de clavos' == 'Clavos sueltos' | 10 |
| CP-65 | `test_precio_de_compra_vacio_o_cero` | N19 | N19: `Failed`: DID NOT RAISE ValidationError | 16 |
| CP-66 | `test_recalcula_el_estado_de_stock` | N24, N29 | N29: `AssertionError`: assert 'Sin stock' == 'Stock bajo' | 10 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-0]` | N25 | N25: `assert 0 == 20` | 9 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-None]` | N25 | N25: `assert None == 20` | 8 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_stock-None]` | N25 | N25: `AssertionError`: assert None == Decimal('40') | 8 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_stock-valor0]` | N25 | N25: `AssertionError`: assert Decimal('-1') == Decimal('40') | 9 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_stock-valor1]` | N25 | N25: `AssertionError`: assert Decimal('3.5') == Decimal('40') | 10 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[categoria-None]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[marca-None]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[modelo-None]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-None]` | M09, N25 | N25: `AssertionError`: assert None == 'Caja de tornillos 6x40' | 8 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-]` | M09, N25 | N25: `AssertionError`: assert '' == 'Caja de tornillos 6x40' | 8 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]` | N25 | N25: `AssertionError`: assert 'xxxxxxxxxxxx...xxxxxxxxxxxxx' == 'Caja de tornillos 6x40' | 9 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor2]` | N25 | N25: `AssertionError`: assert Decimal('-5.00') == Decimal('1000.00') | 9 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor3]` | N25 | N25: `AssertionError`: assert Decimal('5.555') == Decimal('1000.00') | 9 |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[tamano-None]` | M09 | M09: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-68 | `test_modifica_el_umbral_y_recalcula_el_estado` | N29, N31, N33 | N33: `assert None == <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>` | 9 |
| CP-69 | `test_valores_del_umbral[-1-False]` | N32 | N32: `assert -1 == 10` | 8 |
| CP-69 | `test_valores_del_umbral[0-True]` | M99 | M99: `ValidationError`: {'umbral_minimo': ['mutación']} | 8 |
| CP-69 | `test_valores_del_umbral[2.5-False]` | N32 | N32: `assert 2.5 == 10` | 8 |
| CP-69 | `test_valores_del_umbral[None-False]` | N32 | N32: `assert None == 10` | 7 |
| CP-70 | `test_unidades_al_fraccionar` | N34 | N34: `AssertionError`: assert 2 == Decimal('200') | 7 |
| CP-71 | `test_un_paquete_no_fraccionable_no_se_puede_fraccionar` | N35 | N35: `Failed`: DID NOT RAISE ValidationError | 6 |
| CP-72 | `test_descontar_stock` | N40, N41, N43 | N41: `AssertionError`: assert 35 == Decimal('3500') | 11 |
| CP-73 | `test_descontar_stock_invalido[-1]` | N42 | N42: `AssertionError`: assert 'cantidad_a_fraccionar' in {'cant_stock'} | 5 |
| CP-73 | `test_descontar_stock_invalido[0]` | N36, N42 | N36: `Failed`: DID NOT RAISE ValidationError | 5 |
| CP-73 | `test_descontar_stock_invalido[1.5]` | N37, N42 | N37: `TypeError`: unsupported operand type(s) for *: 'float' and 'decimal.Decimal' | 5 |
| CP-73 | `test_descontar_stock_invalido[41]` | N38, N42 | N38: `AssertionError`: assert 'cantidad_a_fraccionar' in {'cant_stock'} | 5 |
| CP-74 | `test_aumentar_stock` | N46, N47, N68 | N47: `assert None is <ProductoFraccionado: CLV001F — Caja de clavos 2 pulgadas - a granel>` | 9 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad0-True]` | N46 | N46: `AssertionError`: assert Decimal('0.00') == Decimal('5') | 7 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad1-False]` | N46, N48 | N48: `AssertionError`: assert Decimal('2.5') == Decimal('0') | 9 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad2-False]` | N44, N45, N49 | N44: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-75 | `test_aumentar_stock_valores[fraccionado-cantidad3-False]` | N49 | N49: `AssertionError`: assert 'cant_stock' in {'cantidad'} | 7 |
| CP-75 | `test_aumentar_stock_valores[fraccionado_por_peso-cantidad4-True]` | N46, N66 | N66: `ValidationError`: {'cant_stock': ['La cantidad en stock debe ser un número entero.']} | 9 |
| CP-75 | `test_aumentar_stock_valores[fraccionado_por_peso-cantidad5-False]` | N46, N48 | N48: `AssertionError`: assert Decimal('12.255') == Decimal('0') | 10 |
| CP-76 | `test_modifica_nombre_y_stock` | N61, N62, N68 | N68: `AssertionError`: assert 'Sin stock' == 'Stock ideal' | 9 |
| CP-77 | `test_datos_invalidos[-stock0-nombre]` | N63 | N63: `AssertionError`: assert '' == 'Caja de clav...as - a granel' | 10 |
| CP-77 | `test_datos_invalidos[Clavos-None-cant_stock]` | N63 | N63: `AssertionError`: assert 'Clavos' == 'Caja de clav...as - a granel' | 9 |
| CP-77 | `test_datos_invalidos[Clavos-stock2-cant_stock]` | N63 | N63: `AssertionError`: assert 'Clavos' == 'Caja de clav...as - a granel' | 10 |
| CP-77 | `test_datos_invalidos[None-stock1-nombre]` | N63 | N63: `AssertionError`: assert None == 'Caja de clavos 2 pulgadas - a granel' | 10 |
| CP-78 | `test_precision_del_stock[fraccionado-stock0-True]` | N92 | N92: `ValidationError`: {'cant_stock': ['mutación']} | 8 |
| CP-78 | `test_precision_del_stock[fraccionado-stock1-False]` | N65 | N65: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-78 | `test_precision_del_stock[fraccionado_por_peso-stock2-True]` | N66 | N66: `ValidationError`: {'cant_stock': ['La cantidad en stock debe ser un número entero.']} | 10 |
| CP-78 | `test_precision_del_stock[fraccionado_por_peso-stock3-False]` | N67 | N67: `Failed`: DID NOT RAISE ValidationError | 9 |
| CP-79 | `test_sincronizar_con_origen` | N64 | N64: `AssertionError`: assert Decimal('0.00') == Decimal('30.00') | 11 |
| CP-80 | `test_calcular_estado_stock[fraccionado-stock0-Sin stock]` | M67 | M67: `AssertionError`: assert Producto.Esta...ck.STOCK_IDEAL == 'Sin stock' | 7 |
| CP-80 | `test_calcular_estado_stock[fraccionado-stock1-Stock ideal]` | N69 | N69: `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' | 7 |
| CP-80 | `test_calcular_estado_stock[fraccionado-stock2-Stock ideal]` | N69 | N69: `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' | 7 |
| CP-80 | `test_calcular_estado_stock[fraccionado_por_peso-stock3-Stock ideal]` | N69 | N69: `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' | 9 |
| CP-81 | `test_baja_del_paquete_y_su_fraccionado` | M76, M77 | M76: `assert False is True` | 8 |
| CP-82 | `test_baja_de_un_paquete_sin_fraccionado` | M77 | M77: `assert False is True` | 8 |
| CP-83 | `test_el_fraccionado_no_se_da_de_baja_por_separado` | M89 | M89: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-84 | `test_guardar_un_dato_invalido` | M48, M49 | M49: `Failed`: DID NOT RAISE ValidationError | 6 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_paquete-valor2]` | M43 | M43: `Failed`: DID NOT RAISE IntegrityError | 7 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_reposicion-0]` | M45 | M45: `Failed`: DID NOT RAISE IntegrityError | 6 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_stock-valor0]` | M47 | M47: `Failed`: DID NOT RAISE IntegrityError | 6 |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[precio_compra-valor1]` | M50 | M50: `Failed`: DID NOT RAISE IntegrityError | 6 |
| CP-86 | `test_la_base_rechaza_codigos_repetidos` | M37 | M37: `Failed`: DID NOT RAISE IntegrityError | 7 |
| CP-87 | `test_la_base_rechaza_un_producto_sin_tamano` | M09 | M09: `Failed`: DID NOT RAISE IntegrityError | 6 |
| CP-88 | `test_baja_rechazada_por_pedido_pendiente` | M78, M86 | M78: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-89 | `test_baja_rechazada_por_consulta_pendiente` | M79, M86 | M79: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-90 | `test_baja_rechazada_por_reserva_pendiente_del_paquete` | M80, M86 | M80: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-91 | `test_baja_rechazada_por_reserva_pendiente_del_fraccionado` | M81, M86 | M81: `Failed`: DID NOT RAISE ValidationError | 7 |
| CP-92 | `test_baja_correcta_consulta_y_avisa_a_descuentos` | M76, M80, M81, M82, M83, M84, M85 | M82: `AssertionError`: Expected 'producto_en_pedido_pendiente' to be called once. Called 2 times. | 11 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[consultas]` | M86 | M86: `assert True is False` | 8 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[descuentos]` | M86, M87 | M87: `assert True is False` | 8 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[pedidos]` | M86 | M86: `assert True is False` | 8 |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[reservas]` | M86 | M86: `assert True is False` | 7 |
| CP-94 | `test_baja_de_un_producto_ya_dado_de_baja[paquete]` | M77, M88 | M88: `Failed`: DID NOT RAISE ValidationError | 8 |
| CP-94 | `test_baja_de_un_producto_ya_dado_de_baja[paquete_fraccionable]` | M77, M90 | M90: `Failed`: DID NOT RAISE ValidationError | 9 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Categoria]` | M25, M28 | M28: `Failed`: DID NOT RAISE ValidationError | 2 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Marca]` | M25, M28 | M28: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Modelo]` | M25, M28 | M28: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Tamano]` | M25, M28 | M28: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-96 | `test_fraccionar_bajo_el_umbral_inicia_la_reposicion` | N73, N77 | N77: `AssertionError`: Expected 'iniciar_reposicion_automatica' to be called once. Called 0 times. | 11 |
| CP-97 | `test_fraccionar_sin_quedar_bajo_el_umbral_no_la_inicia[1]` | N93 | N93: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. | 9 |
| CP-97 | `test_fraccionar_sin_quedar_bajo_el_umbral_no_la_inicia[30]` | N75, N93 | N75: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. | 9 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[alta]` | N76 | N76: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. | 6 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[cambiar_formula]` | N71, N72 | N71: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. | 8 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_stock]` | N72 | N72: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. | 8 |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_umbral]` | N71 | N71: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. | 7 |
| CP-99 | `test_falla_de_la_reposicion_no_deshace_el_fraccionamiento` | N73, N74, N77 | N74: `RuntimeError`: Falla del módulo | 18 |
| CP-100 | `test_alta_de_un_producto_expirable_solicita_su_descuento[None]` | M73, M74 | M73: `AssertionError`: assert 1 == 2 | 8 |
| CP-100 | `test_alta_de_un_producto_expirable_solicita_su_descuento[descuento creado]` | M73, M74 | M73: `AssertionError`: assert 1 == 2 | 8 |
| CP-101 | `test_alta_de_un_producto_no_expirable` | M75 | M75: `AssertionError`: Expected 'solicitar_descuento_expiracion' to not have been called. Called 2 times. | 5 |
| CP-102 | `test_falla_del_modulo_de_descuentos_en_el_alta` | M70 | M70: `assert not True` | 5 |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[fraccionado]` | N87 | N87: `AssertionError`: Expected 'solicitar_carga_de_lotes' to be called once. Called 0 times. | 9 |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[paquete]` | N87 | N87: `AssertionError`: Expected 'solicitar_carga_de_lotes' to be called once. Called 0 times. | 8 |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[fraccionado]` | N85, N88 | N85: `AssertionError`: expected call not found. | 9 |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[paquete]` | N85, N88 | N85: `AssertionError`: expected call not found. | 8 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[alta]` | N79 | N79: error de preparación: `NotImplementedError`: Módulo de descuentos no implementado (DEP-07b). | 5 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[fraccionar]` | N79, N81, N82 | N81: `AssertionError`: Expected 'descontar_unidades_de_lotes' to not have been called. Called 1 times. | 8 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[no_expirable]` | N78, N79 | N78: `AssertionError`: Expected 'solicitar_carga_de_lotes' to not have been called. Called 1 times. | 7 |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[sin_cambio_de_stock]` | N79, N80 | N80: `AssertionError`: Expected 'solicitar_carga_de_lotes' to not have been called. Called 1 times. | 6 |
| CP-113 | `test_codigo_de_fraccionado_en_un_paquete_no_fraccionable` | M68 | M68: `Failed`: DID NOT RAISE ValidationError | 1 |
| CP-114 | `test_precio_de_venta_fuera_de_rango[precio0-True]` | M52 | M52: `ValidationError`: {'precio_compra': ['Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).']} | 12 |
| CP-114 | `test_precio_de_venta_fuera_de_rango[precio1-False]` | N16, N17 | N16: `DataError`: desbordamiento de campo numeric | 5 |
| CP-115 | `test_precio_de_venta_fuera_de_rango_al_modificar[precio0-True]` | M52 | M52: `ValidationError`: {'precio_compra': ['Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).']} | 14 |
| CP-115 | `test_precio_de_venta_fuera_de_rango_al_modificar[precio1-False]` | N16 | N16: `DataError`: desbordamiento de campo numeric | 11 |
| CP-116 | `test_formula_que_supera_el_precio_de_venta_maximo[9879-True]` | M52 | M52: `ValidationError`: {'precio_compra': ['Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).']} | 15 |
| CP-116 | `test_formula_que_supera_el_precio_de_venta_maximo[9880-False]` | M52, N04, N07 | N04: `assert (21, 9880) == (21, 103)` | 20 |
| CP-117 | `test_recalculo_omite_productos_dados_de_baja` | N06 | N06: `AssertionError`: assert Decimal('1500.00') == Decimal('2240.00') | 22 |
| CP-118 | `test_aplicar_redondea_la_mitad_hacia_arriba[precio_compra0-esperado0]` | M91, N12, N13 | N12: `AssertionError`: assert Decimal('0.02') == Decimal('0.03') | 2 |
| CP-118 | `test_aplicar_redondea_la_mitad_hacia_arriba[precio_compra1-esperado1]` | M91, N13 | N13: `AssertionError`: assert Decimal('0.07') == Decimal('0.08') | 2 |
| CP-119 | `test_precio_del_fraccionado_redondea_la_mitad_hacia_arriba` | N14 | N14: `AssertionError`: assert Decimal('0.02') == Decimal('0.03') | 14 |
| CP-120 | `test_fraccionar` | N40, N43, N46, N51, N52, N54, N60, N68 | N68: `AssertionError`: assert 'Sin stock' == 'Stock ideal' | 17 |
| CP-121 | `test_fraccionar_cantidad_invalida[0]` | N36, N42 | N36: `AssertionError`: assert 'cantidad_a_fraccionar' in {'cant_stock'} | 8 |
| CP-121 | `test_fraccionar_cantidad_invalida[41]` | N38, N42 | N38: `AssertionError`: assert 'cantidad_a_fraccionar' in {'cant_stock'} | 8 |
| CP-121 | `test_fraccionar_un_producto_dado_de_baja` | N50 | N50: `Failed`: DID NOT RAISE ValidationError | 11 |
| CP-121 | `test_fraccionar_un_producto_no_fraccionable` | N35 | N35: `AttributeError`: 'NoneType' object has no attribute 'aumentar_stock' | 6 |
| CP-122 | `test_fraccionar_un_expirable_avisa_a_descuentos[None]` | N53, N55, N81, N82 | N55: `AssertionError`: expected call not found. | 19 |
| CP-122 | `test_fraccionar_un_expirable_avisa_a_descuentos[propuesta0]` | N53, N55, N56, N81, N82 | N56: `AssertionError`: assert None == [{'fecha_expiracion': datetime.date(2026, 11, 30), 'cant_unidades': Decimal('200')}] | 19 |
| CP-122 | `test_fraccionar_un_expirable_avisa_a_descuentos[propuesta1]` | N53, N55, N56, N81, N82 | N56: `assert None == []` | 19 |
| CP-123 | `test_falla_de_descuentos_al_fraccionar` | N57, N58, N59 | N58: `AssertionError`: assert Decimal('38') == Decimal('40') | 11 |
| CP-125 | `test_si_la_operacion_falla_no_se_inicia_la_reposicion` | N73 | N73: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. | 11 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion[nuevo_stock0-apps.inventario.models.solicitar_carga_de_lotes]` | N84, N87 | N84: `AssertionError`: assert Decimal('60') == Decimal('40') | 9 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion[nuevo_stock1-apps.inventario.models.descontar_unidades_de_lotes]` | N84, N88 | N84: `AssertionError`: assert Decimal('20') == Decimal('40') | 9 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion_del_fraccionado[anterior0-nuevo0-apps.inventario.models.solicitar_carga_de_lotes]` | N84, N86, N87 | N86: `AssertionError`: assert Decimal('5.00') == Decimal('0') | 11 |
| CP-126 | `test_falla_del_aviso_deshace_la_modificacion_del_fraccionado[anterior1-nuevo1-apps.inventario.models.descontar_unidades_de_lotes]` | N84, N86, N88 | N86: `AssertionError`: assert Decimal('4.00') == Decimal('10') | 10 |

---

## 4. Resultado por mutación

| Mutación | Regla alterada | CP que deberían detectarla | CP que la detectaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|
| M01 | cod_producto con 21 caracteres en lugar de 20 | CP-01 | CP-01 (1 caso) | Detectada | `AssertionError`: Producto.cod_producto.max_length |
| M02 | nombre del producto con 101 caracteres en lugar de 100 | CP-01, CP-41 | CP-01, CP-41, CP-67 (3 casos) | Detectada | `AssertionError`: Producto.nombre.max_length |
| M03 | precio_venta decimal(10,2) en lugar de (12,2) | CP-01 | CP-01, CP-46, CP-114, CP-115, CP-116 (6 casos) | Detectada | `AssertionError`: Producto.precio_venta.max_digits |
| M04 | Producto.baja por defecto verdadero | CP-01, CP-33, CP-53 | CP-01, CP-12, CP-13, CP-21, CP-22, CP-33, CP-53, CP-81, CP-82, CP-83 y 18 CP más (44 casos) | Detectada | `AssertionError`: Producto.baja.default |
| M05 | cant_stock decimal(12,2) en lugar de (10,2) | CP-01 | CP-01 (1 caso) | Detectada | `AssertionError`: Producto.cant_stock.max_digits |
| M06 | estado_stock de 30 caracteres en lugar de 20 | CP-01 | CP-01 (1 caso) | Detectada | `AssertionError`: Producto.estado_stock.max_length |
| M07 | precio_compra decimal(12,2) en lugar de (10,2) | CP-02, CP-46 | CP-02, CP-46 (2 casos) | Detectada | `AssertionError`: ProductoEmpaquetado.precio_compra.max_digits |
| M08 | cant_paquete con 3 decimales en lugar de 2 | CP-02, CP-43 | CP-02, CP-43 (2 casos) | Detectada | `AssertionError`: ProductoEmpaquetado.cant_paquete.decimal_places |
| M09 | datos obligatorios del producto pasan a opcionales | CP-01, CP-38, CP-87, CP-67 | CP-01, CP-02, CP-38, CP-39, CP-42, CP-56, CP-67, CP-77, CP-87 (22 casos) | Detectada | `AssertionError`: Producto.cod_producto.null |
| M10 | producto_origen deja de ser uno a uno | CP-03, CP-60 | CP-03, CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37 y 77 CP más (177 casos) | Detectada | `AssertionError`: ProductoFraccionado.producto_origen.one_to_one |
| M11 | el fraccionado tiene umbral mínimo | CP-03 | CP-03 (1 caso) | Detectada | `Failed`: DID NOT RAISE FieldDoesNotExist |
| M12 | nombre de las clasificaciones con 31 caracteres | CP-04, CP-16 | CP-04, CP-16 (8 casos) | Detectada | `AssertionError`: Categoria.nombre.max_length |
| M13 | nombre de las clasificaciones puede quedar vacío | CP-16 | CP-16 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M14 | clasificaciones dadas de baja por defecto | CP-04, CP-15 | CP-04, CP-15, CP-17, CP-18, CP-19, CP-20, CP-21, CP-22, CP-24, CP-28 y 4 CP más (50 casos) | Detectada | `AssertionError`: Categoria.baja.default |
| M15 | categoría padre obligatoria | CP-04, CP-23 | CP-04, CP-12, CP-13, CP-15, CP-16, CP-17, CP-18, CP-19, CP-20, CP-21 y 96 CP más (234 casos) | Detectada | `AssertionError`: Categoria.padre.null |
| M16 | IVA puede ser nulo | CP-05 | CP-05 (1 caso) | Detectada | `AssertionError`: FormulaCalculo.iva.null |
| M17 | obtener_formula crea una fórmula nueva cada vez | CP-06 | CP-06, CP-12, CP-13, CP-114, CP-115, CP-116, CP-117 (10 casos) | Detectada | `assert 1 == 2` |
| M18 | IVA por defecto 22 en lugar de 21 | CP-07, CP-34 | CP-07, CP-08, CP-11, CP-34, CP-54, CP-62, CP-63, CP-65, CP-79, CP-116 y 1 CP más (19 casos) | Detectada | `assert 22 == 21` |
| M19 | ganancia por defecto 100 en lugar de 103 | CP-07, CP-34 | CP-07, CP-08, CP-09, CP-11, CP-34, CP-54, CP-62, CP-63, CP-65, CP-79 y 3 CP más (21 casos) | Detectada | `assert 100 == 103` |
| M20 | la base acepta IVA 0 y 100 | CP-14 | CP-14 (2 casos) | Detectada | `Failed`: DID NOT RAISE IntegrityError |
| M21 | la base acepta ganancia 0 | CP-14 | CP-14 (1 caso) | Detectada | `Failed`: DID NOT RAISE IntegrityError |
| M22 | factor de la fórmula sin el 100 % | CP-34, CP-54, CP-08 | CP-08, CP-09, CP-12, CP-13, CP-34, CP-54, CP-62, CP-63, CP-65, CP-79 y 6 CP más (22 casos) | Detectada | `AssertionError`: assert Decimal('1240.00') == Decimal('2240.00') |
| M23 | unicidad también entre dadas de baja (D-16) | CP-18 | CP-18 (4 casos) | Detectada | `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} |
| M24 | la base distingue mayúsculas en la unicidad | CP-19, CP-32 | CP-17, CP-19, CP-28, CP-30, CP-32 (15 casos) | Detectada | `Failed`: DID NOT RAISE IntegrityError |
| M25 | la baja de una clasificación no la marca como dada de baja | CP-18, CP-20, CP-22, CP-31, CP-95 | CP-18, CP-20, CP-22, CP-28, CP-31, CP-95 (18 casos) | Detectada | `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} |
| M26 | la baja de una clasificación no controla los productos activos | CP-21 | CP-21 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M27 | los productos dados de baja cuentan como asignados (D-14) | CP-22 | CP-22 (4 casos) | Detectada | `assert <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>]` |
| M28 | dar de baja una clasificación ya dada de baja no se rechaza (D-49) | CP-95 | CP-95 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M29 | subcategorías activas devuelve las dadas de baja | CP-24, CP-31 | CP-24, CP-31 (2 casos) | Detectada | `assert [] == [<Categoria: Manuales>]` |
| M30 | la baja de una categoría no controla sus subcategorías (D-17) | CP-31 | CP-31 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M31 | una subcategoría puede llamarse como su padre | CP-26 | CP-26 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M32 | la comparación con el padre distingue mayúsculas | CP-26 | CP-26 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M33 | profundidad máxima de 4 niveles en lugar de 3 | CP-25 | CP-25 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M34 | la unicidad de las raíces se aplica a todas las categorías | CP-27, CP-29 | CP-27, CP-29 (2 casos) | Detectada | `ValidationError`: {'nombre': ['Ya existe una categoría con ese nombre.']} |
| M35 | el código acepta cualquier carácter (D-21) | CP-39, CP-58 | CP-39, CP-58 (9 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M36 | el código puede quedar vacío | CP-39 | CP-38, CP-39, CP-56 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M37 | el código no es único | CP-01, CP-40, CP-57, CP-86 | CP-01, CP-40, CP-57, CP-86 (5 casos) | Detectada | `AssertionError`: Producto.cod_producto.unique |
| M38 | tipo de medición sin lista de valores | CP-42 | CP-42 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M39 | tipo de medición guarda los valores viejos | CP-33, CP-42 | CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37, CP-39 y 76 CP más (177 casos) | Detectada | error de preparación: `ValidationError`: {'tipo_medicion': ["El valor 'Unidades' no es una opción válida."]} |
| M40 | estado de stock guarda los valores viejos | CP-48, CP-53 | CP-48, CP-49, CP-53, CP-66, CP-68, CP-72, CP-74, CP-76, CP-80, CP-120 (21 casos) | Detectada | `AssertionError`: assert 'stock_ideal' == 'Stock ideal' |
| M41 | tipo de producto guarda los valores viejos | CP-33, CP-53 | CP-33, CP-53 (2 casos) | Detectada | `AssertionError`: assert 'empaquetado' == 'Empaquetado' |
| M42 | el fraccionado se registra como empaquetado | CP-53 | CP-53 (1 caso) | Detectada | `AssertionError`: assert 'Empaquetado' == 'Fraccionado' |
| M43 | contenido por paquete acepta 0 | CP-43, CP-85 | CP-43, CP-85 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M44 | contenido por unidades acepta decimales | CP-43 | CP-43 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M45 | cantidad de reposición acepta 0 | CP-44, CP-85 | CP-44, CP-67, CP-85 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M46 | save() no controla decimales en campos enteros (D-60) | CP-44, CP-47 | CP-44, CP-47, CP-69 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M47 | cantidad en stock acepta negativos | CP-45, CP-85 | CP-45, CP-67, CP-77, CP-85 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M48 | Producto.clean no controla que el stock sea entero | CP-45, CP-84 | CP-45, CP-67, CP-75, CP-78, CP-84 (6 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M49 | el empaquetado admite stock con decimales (D-20) | CP-45, CP-84 | CP-45, CP-67, CP-84 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M50 | precio de compra acepta negativos | CP-46, CP-85 | CP-46, CP-67, CP-85 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M51 | umbral mínimo acepta negativos | CP-47 | CP-47, CP-69 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M52 | precio de venta máximo menor (D-59) | CP-46, CP-114, CP-115, CP-116 | CP-46, CP-114, CP-115, CP-116 (5 casos) | Detectada | `ValidationError`: {'precio_compra': ['Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).']} |
| M53 | crear() deja pasar los opcionales vacíos como nulos | CP-37 | CP-37 (1 caso) | Detectada | `ValidationError`: {'cant_stock': ['Este campo no puede ser nulo.'], 'umbral_minimo': ['Este campo no puede ser nulo.'], 'cant_reposicion': ['Este campo no puede ser nul… |
| M54 | umbral por defecto 31 en lugar de 30 | CP-37 | CP-37 (1 caso) | Detectada | `assert 31 == 30` |
| M55 | reposición por defecto 51 en lugar de 50 | CP-37 | CP-37 (1 caso) | Detectada | `assert 51 == 50` |
| M56 | stock por defecto 1 en lugar de 0 | CP-37 | CP-37 (1 caso) | Detectada | `AssertionError`: assert Decimal('1.00') == Decimal('0') |
| M57 | precio de compra por defecto 1 en lugar de 0 | CP-35 | CP-13, CP-35, CP-36 (3 casos) | Detectada | `AssertionError`: assert Decimal('1.00') == Decimal('0') |
| M58 | crear() ignora la cantidad de reposición cargada | CP-33, CP-44 | CP-33, CP-44, CP-67 (19 casos) | Detectada | `AssertionError`: cant_reposicion |
| M59 | estado: stock 0 no es 'Sin stock' | CP-48, CP-49 | CP-48, CP-49 (3 casos) | Detectada | `AssertionError`: assert 'Stock bajo' == 'Sin stock' |
| M60 | estado: comparación con el umbral invertida | CP-48, CP-49 | CP-48, CP-49, CP-66, CP-68, CP-72, CP-120 (10 casos) | Detectada | `AssertionError`: assert 'Stock bajo' == 'Stock ideal' |
| M61 | estado: igual al umbral es 'Stock bajo' (D-11) | CP-49 | CP-49 (1 caso) | Detectada | `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' |
| M62 | precio del fraccionado desde el precio de compra (D-29) | CP-54 | CP-12, CP-54, CP-63, CP-65, CP-79, CP-117, CP-119 (7 casos) | Detectada | `AssertionError`: assert Decimal('10.00') == Decimal('22.40') |
| M63 | sufijo del nombre del fraccionado distinto | CP-51, CP-59 | CP-51, CP-59, CP-77 (6 casos) | Detectada | `AssertionError`: assert 'Caja de clav...adas a granel' == 'Caja de clav...as - a granel' |
| M64 | el fraccionado arranca con stock 1 | CP-53 | CP-53, CP-74, CP-75, CP-77, CP-99, CP-120, CP-121, CP-122, CP-123, CP-126 (22 casos) | Detectada | `AssertionError`: assert Decimal('1.00') == Decimal('0') |
| M65 | el fraccionado no hereda la marca | CP-52 | CP-12, CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-59, CP-60, CP-63 y 36 CP más (82 casos) | Detectada | `ValidationError`: {'marca': ['Este campo no puede ser nulo.']} |
| M66 | el fraccionado no hereda si es expirable | CP-52 | CP-52, CP-100, CP-103, CP-104, CP-126 (7 casos) | Detectada | `AssertionError`: es_expirable |
| M67 | estado del fraccionado siempre 'Stock ideal' | CP-53, CP-80 | CP-53, CP-80 (2 casos) | Detectada | `AssertionError`: assert 'Stock ideal' == 'Sin stock' |
| M68 | se acepta código de fraccionado en un producto no fraccionable (D-57) | CP-113 | CP-113 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M69 | el error del código del fraccionado queda en cod_producto | CP-56, CP-57, CP-58 | CP-56, CP-57, CP-58 (5 casos) | Detectada | `AssertionError`: assert 'cod_fraccionable' in {'cod_producto'} |
| M70 | crear() sin transacción | CP-56, CP-57, CP-102 | CP-56, CP-57, CP-102 (3 casos) | Detectada | `assert not True` |
| M71 | crear() siempre crea el fraccionado | CP-55 | CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37, CP-39 y 34 CP más (94 casos) | Detectada | error de preparación: `ValidationError`: {'producto_origen': ['El paquete de origen debe estar marcado como fraccionable.'], 'cod_fraccionable': ['Este campo no puede ser nulo.']} |
| M72 | crear() nunca crea el fraccionado | CP-50 | CP-12, CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-56, CP-57, CP-58 y 33 CP más (70 casos) | Detectada | `RelatedObjectDoesNotExist`: ProductoEmpaquetado has no producto_fraccionado.. Did you mean: 'productofraccionado'? |
| M73 | no se pide el descuento por expiración del paquete | CP-100 | CP-100 (2 casos) | Detectada | `AssertionError`: assert 1 == 2 |
| M74 | no se pide el descuento por expiración del fraccionado | CP-100 | CP-100 (2 casos) | Detectada | `AssertionError`: assert 1 == 2 |
| M75 | se pide el descuento aunque no sea expirable | CP-101 | CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37, CP-39 y 65 CP más (151 casos) | Detectada | `AssertionError`: Expected 'solicitar_descuento_expiracion' to not have been called. Called 2 times. |
| M76 | la baja del paquete no da de baja al fraccionado (D-30) | CP-81, CP-92 | CP-81, CP-92, CP-94 (3 casos) | Detectada | `assert False is True` |
| M77 | la baja del paquete no lo marca como dado de baja | CP-22, CP-81, CP-82, CP-94 | CP-22, CP-81, CP-82, CP-92, CP-94, CP-117, CP-121 (11 casos) | Detectada | `assert <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>]` |
| M78 | no se consultan pedidos pendientes (DEP-01) | CP-88 | CP-88, CP-92, CP-93 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M79 | no se consultan consultas pendientes (DEP-02) | CP-89 | CP-89, CP-92, CP-93 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M80 | no se consultan reservas del paquete (DEP-03) | CP-90, CP-92 | CP-90, CP-92 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M81 | no se consultan reservas del fraccionado (D-51) | CP-91, CP-92 | CP-91, CP-92 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M82 | a pedidos también se le pregunta por el fraccionado (D-51) | CP-92 | CP-92 (1 caso) | Detectada | `AssertionError`: Expected 'producto_en_pedido_pendiente' to be called once. Called 2 times. |
| M83 | a consultas también se le pregunta por el fraccionado (D-51) | CP-92 | CP-92 (1 caso) | Detectada | `AssertionError`: Expected 'producto_en_consulta_pendiente' to be called once. Called 2 times. |
| M84 | no se avisa a descuentos la baja del paquete (DEP-04) | CP-92 | CP-92 (1 caso) | Detectada | `AssertionError`: assert 1 == 2 |
| M85 | no se avisa a descuentos la baja del fraccionado (DEP-04) | CP-92 | CP-92 (1 caso) | Detectada | `AssertionError`: assert 1 == 2 |
| M86 | se modifica antes de consultar a los otros módulos (D-44) | CP-88, CP-89, CP-90, CP-91, CP-93 | CP-88, CP-89, CP-90, CP-91, CP-93 (8 casos) | Detectada | `assert True is False` |
| M87 | la baja del paquete sin transacción (D-48) | CP-93 | CP-93 (1 caso) | Detectada | `assert True is False` |
| M88 | dar de baja un paquete ya dado de baja no se rechaza (D-49) | CP-94 | CP-94 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M89 | el fraccionado se puede dar de baja por separado (D-50) | CP-83 | CP-83 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M90 | dar de baja un fraccionado ya dado de baja no se rechaza (D-49) | CP-94 | CP-94 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M91 | el precio de venta no se redondea a centavos (D-13) | CP-09, CP-118 | CP-09, CP-22, CP-61, CP-62, CP-63, CP-64, CP-65, CP-66, CP-68, CP-69 y 23 CP más (46 casos) | Detectada | `AssertionError`: assert Decimal('0.7392') == Decimal('0.74') |
| M92 | con precio de compra 0 se aplica igual la fórmula (D-19) | CP-36 | — (0 casos) | **No detectada** | — |
| M93 | save() no convierte un precio de compra nulo en 0 (D-01) | CP-35 | — (0 casos) | **No detectada** | — |
| M94 | rechaza códigos válidos (TOR001, 7791234567890, a1) | CP-39 | CP-12, CP-13, CP-21, CP-22, CP-33, CP-34, CP-35, CP-36, CP-37, CP-39 y 48 CP más (123 casos) | Detectada | `ValidationError`: {'cod_producto': ['mutación']} |
| M95 | rechaza contenidos válidos (1, 50, 0,25, 25) | CP-43 | CP-43, CP-54, CP-60, CP-70, CP-75, CP-78, CP-80 (12 casos) | Detectada | `ValidationError`: {'cant_paquete': ['mutación']} |
| M96 | rechaza la reposición válida 50 | CP-44 | CP-37, CP-44 (2 casos) | Detectada | `ValidationError`: {'cant_reposicion': ['mutación']} |
| M97 | rechaza stocks válidos del empaquetado (0, 15, 12) | CP-45 | CP-37, CP-45, CP-48, CP-54, CP-60, CP-70, CP-75, CP-78, CP-80 (13 casos) | Detectada | `ValidationError`: {'cant_stock': ['mutación']} |
| M98 | rechaza precios de compra válidos (0,01, 1500,50) | CP-46 | CP-46 (2 casos) | Detectada | `ValidationError`: {'precio_compra': ['mutación']} |
| M99 | rechaza umbrales válidos (0, 30) | CP-47, CP-69 | CP-37, CP-47, CP-69 (4 casos) | Detectada | `ValidationError`: {'umbral_minimo': ['mutación']} |
| M100 | contenido por paquete acepta negativos | CP-43 | CP-43, CP-85 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M101 | precio de compra acepta 3 decimales | CP-46 | CP-02, CP-46, CP-67, CP-114, CP-115, CP-116 (8 casos) | Detectada | `ValidationError`: {'precio_compra': ['Asegúrese de que no existan mas de 7 dígitos antes del punto decimal.']} |
| M102 | tipo de medición puede quedar vacío | CP-42 | CP-38, CP-42 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N01 | modificar la fórmula no la guarda | CP-10 | CP-10, CP-11, CP-12, CP-114, CP-115, CP-116, CP-117 (19 casos) | Detectada | `assert (21, 103) == (1, 1)` |
| N02 | modificar la fórmula no recalcula los precios (CU-23) | CP-12 | CP-12, CP-116, CP-117 (4 casos) | Detectada | `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') |
| N03 | modificar la fórmula no vuelve a cargar el objeto ante un error | CP-11 | CP-11 (7 casos) | Detectada | `assert (0, 50) == (21, 103)` |
| N04 | modificar la fórmula sin transacción (D-48) | CP-116 | CP-116 (1 caso) | Detectada | `assert (21, 9880) == (21, 103)` |
| N05 | modificar la fórmula no devuelve la fórmula (DSD CO-26) | CP-10 | CP-10 (4 casos) | Detectada | `assert None is <FormulaCalculo: (100% + 1% + 1%) / 100 = 1.02>` |
| N06 | el recálculo incluye los productos dados de baja (D-66) | CP-117 | CP-117 (1 caso) | Detectada | `AssertionError`: assert Decimal('1500.00') == Decimal('2240.00') |
| N07 | el recálculo no nombra el producto que supera el máximo (D-65) | CP-116 | CP-116 (1 caso) | Detectada | `AssertionError`: assert 'TOR001' in 'Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).' |
| N08 | la fórmula no controla decimales en IVA y ganancia (D-60) | CP-11 | CP-11 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N09 | IVA admite 100 | CP-11 | CP-11, CP-14 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N10 | ganancia admite 0 | CP-11 | CP-11, CP-14 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N11 | IVA rechaza valores válidos del borde (1 y 99) | CP-10 | CP-10, CP-118 (4 casos) | Detectada | `ValidationError`: {'iva': ['Asegúrese de que este valor sea mayor o igual a 2.']} |
| N12 | precio de venta con redondeo bancario en lugar de comercial (D-68) | CP-118 | CP-118 (1 caso) | Detectada | `AssertionError`: assert Decimal('0.02') == Decimal('0.03') |
| N13 | precio de venta redondeado hacia abajo | CP-09, CP-118 | CP-09, CP-116, CP-118, CP-119 (5 casos) | Detectada | `AssertionError`: assert Decimal('0.73') == Decimal('0.74') |
| N14 | precio del fraccionado con redondeo bancario (D-68) | CP-119 | CP-119 (1 caso) | Detectada | `AssertionError`: assert Decimal('0.02') == Decimal('0.03') |
| N15 | el nombre repetido se informa como error general y no en nombre (D-37) | CP-17, CP-28, CP-30 | CP-17, CP-28, CP-30 (15 casos) | Detectada | `AssertionError`: assert 'nombre' in {'__all__'} |
| N16 | no se controla que el precio de venta supere el máximo | CP-114, CP-115 | CP-114, CP-115, CP-116 (3 casos) | Detectada | `DataError`: desbordamiento de campo numeric |
| N17 | precio de venta máximo mayor (D-59) | CP-114 | CP-114, CP-115, CP-116 (3 casos) | Detectada | `DataError`: desbordamiento de campo numeric |
| N18 | el máximo del precio de venta rechaza el propio máximo | CP-114 | — (0 casos) | **No detectada** | — |
| N19 | modificar acepta un precio de compra vacío (D-61, D-63) | CP-65 | CP-65 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N20 | modificar ignora el nombre | CP-61 | CP-61, CP-67 (4 casos) | Detectada | `AssertionError`: nombre |
| N21 | modificar ignora la marca | CP-61, CP-63 | CP-61, CP-63, CP-67 (3 casos) | Detectada | `AssertionError`: marca |
| N22 | modificar ignora el precio de compra | CP-61, CP-62 | CP-61, CP-62, CP-63, CP-65, CP-67, CP-115 (8 casos) | Detectada | `AssertionError`: precio_compra |
| N23 | modificar ignora la cantidad de reposición | CP-61 | CP-61, CP-67 (3 casos) | Detectada | `AssertionError`: cant_reposicion |
| N24 | modificar ignora el stock | CP-61, CP-66 | CP-61, CP-66, CP-67, CP-103, CP-104, CP-126 (9 casos) | Detectada | `AssertionError`: cant_stock |
| N25 | modificar no vuelve a cargar el objeto ante un error | CP-67 | CP-67, CP-126 (12 casos) | Detectada | `assert 0 == 20` |
| N26 | el guardado del empaquetado no propaga al fraccionado | CP-63 | CP-12, CP-63, CP-65, CP-117 (4 casos) | Detectada | `assert <Marca: Bahco> == <Marca: Fischer>` |
| N27 | la propagación pisa el nombre del fraccionado | CP-64 | CP-64 (1 caso) | Detectada | `AssertionError`: assert 'Caja de clavos' == 'Clavos sueltos' |
| N28 | la propagación pisa el stock del fraccionado | CP-64 | CP-64, CP-99, CP-120, CP-121, CP-122 (7 casos) | Detectada | `AssertionError`: assert Decimal('3.00') == Decimal('7') |
| N29 | el guardado del empaquetado no recalcula el estado de stock | CP-48, CP-66, CP-68 | CP-48, CP-66, CP-68, CP-72, CP-120 (6 casos) | Detectada | `AssertionError`: assert 'Sin stock' == 'Stock ideal' |
| N30 | el guardado del empaquetado no recalcula el precio de venta | CP-34, CP-62 | CP-12, CP-13, CP-34, CP-54, CP-62, CP-63, CP-65, CP-79, CP-114, CP-115 y 3 CP más (14 casos) | Detectada | `AssertionError`: assert Decimal('0.00') == Decimal('2240.00') |
| N31 | modificar el umbral no lo guarda | CP-68 | CP-68, CP-69 (5 casos) | Detectada | `AssertionError`: assert Producto.Esta...ck.STOCK_IDEAL == 'Stock bajo' |
| N32 | modificar el umbral no vuelve a cargar el objeto ante un error | CP-69 | CP-69 (3 casos) | Detectada | `assert -1 == 10` |
| N33 | modificar el umbral no devuelve el producto (DSD CO-31) | CP-68 | CP-68 (1 caso) | Detectada | `assert None == <ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>` |
| N34 | las unidades al fraccionar no multiplican por el contenido | CP-70 | CP-70, CP-72, CP-99, CP-120, CP-122 (7 casos) | Detectada | `AssertionError`: assert 2 == Decimal('200') |
| N35 | se calculan unidades de un paquete no fraccionable (RF-04) | CP-71, CP-121 | CP-71, CP-121 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N36 | descontar acepta 0 paquetes | CP-73, CP-121 | CP-73, CP-121 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N37 | descontar acepta cantidades con decimales | CP-73 | CP-73 (1 caso) | Detectada | `TypeError`: unsupported operand type(s) for *: 'float' and 'decimal.Decimal' |
| N38 | descontar acepta más paquetes que el stock | CP-73, CP-121 | CP-73, CP-121 (2 casos) | Detectada | `AssertionError`: assert 'cantidad_a_fraccionar' in {'cant_stock'} |
| N39 | descontar rechaza una cantidad igual al stock | CP-73 | — (0 casos) | **No detectada** | — |
| N40 | descontar no resta del stock | CP-72, CP-120 | CP-72, CP-96, CP-99, CP-120, CP-122 (7 casos) | Detectada | `AssertionError`: assert Decimal('40.00') == Decimal('5') |
| N41 | descontar devuelve los paquetes y no las unidades | CP-72 | CP-72, CP-99, CP-120, CP-122 (6 casos) | Detectada | `AssertionError`: assert 35 == Decimal('3500') |
| N42 | el error de la cantidad a fraccionar se informa en otro campo | CP-73, CP-121 | CP-73, CP-121 (6 casos) | Detectada | `AssertionError`: assert 'cantidad_a_fraccionar' in {'cant_stock'} |
| N43 | descontar no guarda | CP-72, CP-120 | CP-72, CP-96, CP-99, CP-120, CP-122 (7 casos) | Detectada | `AssertionError`: assert Decimal('40.00') == Decimal('5') |
| N44 | aumentar acepta 0 | CP-75 | CP-75 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N45 | aumentar acepta negativos | CP-75 | CP-75 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N46 | aumentar no suma | CP-74, CP-120, CP-75 | CP-74, CP-75, CP-99, CP-120, CP-122 (10 casos) | Detectada | `AssertionError`: assert Decimal('0.00') == Decimal('200') |
| N47 | aumentar no devuelve el producto (DSD CO-29) | CP-74 | CP-74 (1 caso) | Detectada | `assert None is <ProductoFraccionado: CLV001F — Caja de clavos 2 pulgadas - a granel>` |
| N48 | aumentar no vuelve a cargar el objeto ante un error | CP-75 | CP-75 (2 casos) | Detectada | `AssertionError`: assert Decimal('2.5') == Decimal('0') |
| N49 | el error de aumentar se informa en otro campo | CP-75 | CP-75 (2 casos) | Detectada | `AssertionError`: assert 'cant_stock' in {'cantidad'} |
| N50 | se fracciona un producto dado de baja (D-75) | CP-121 | CP-121 (1 caso) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N51 | fraccionar no suma las unidades al fraccionado | CP-120 | CP-99, CP-120, CP-122 (5 casos) | Detectada | `AssertionError`: assert Decimal('0.00') == Decimal('300') |
| N52 | fraccionar suma los paquetes y no las unidades | CP-120 | CP-99, CP-120, CP-122 (5 casos) | Detectada | `AssertionError`: assert Decimal('3.00') == Decimal('300') |
| N53 | fraccionar un expirable no avisa a descuentos (DEP-07c) | CP-122 | CP-122, CP-123, CP-125 (5 casos) | Detectada | `AssertionError`: Expected 'descontar_lotes_por_fraccionamiento' to be called once. Called 0 times. |
| N54 | fraccionar avisa a descuentos aunque no sea expirable | CP-120 | CP-96, CP-97, CP-99, CP-120 (5 casos) | Detectada | `AssertionError`: assert (<ProductoEmp...44987060448'>) == (<ProductoEmp...granel>, None) |
| N55 | fraccionar avisa las unidades en lugar de los paquetes | CP-122 | CP-122 (3 casos) | Detectada | `AssertionError`: expected call not found. |
| N56 | fraccionar descarta la propuesta de lotes | CP-122 | CP-122 (2 casos) | Detectada | `AssertionError`: assert None == [{'fecha_expiracion': datetime.date(2026, 11, 30), 'cant_unidades': Decimal('200')}] |
| N57 | fraccionar sin transacción (D-48) | CP-123 | CP-123, CP-125 (2 casos) | Detectada | `AssertionError`: assert Decimal('38.00') == Decimal('40') |
| N58 | fraccionar no vuelve a cargar los objetos ante un error | CP-123 | CP-123 (1 caso) | Detectada | `AssertionError`: assert Decimal('38') == Decimal('40') |
| N59 | fraccionar no vuelve a cargar el fraccionado ante un error | CP-123 | CP-123 (1 caso) | Detectada | `AssertionError`: assert Decimal('200') == Decimal('0') |
| N60 | fraccionar no devuelve el empaquetado y el fraccionado | CP-120 | CP-120, CP-122 (4 casos) | Detectada | `assert (None, None, None) == (<ProductoEmp...granel>, None)` |
| N61 | modificar el fraccionado ignora el nombre | CP-76 | CP-64, CP-76, CP-77 (4 casos) | Detectada | `AssertionError`: assert 'Caja de clav...as - a granel' == 'Clavos sueltos 2 pulgadas' |
| N62 | modificar el fraccionado ignora el stock | CP-76 | CP-64, CP-76, CP-77, CP-78, CP-103, CP-104, CP-126 (12 casos) | Detectada | `AssertionError`: assert Decimal('0.00') == Decimal('150') |
| N63 | modificar el fraccionado no vuelve a cargar el objeto ante un error | CP-77 | CP-77, CP-126 (6 casos) | Detectada | `AssertionError`: assert '' == 'Caja de clav...as - a granel' |
| N64 | sincronizar no recalcula el precio del fraccionado (DSD CO-04) | CP-79, CP-63 | CP-12, CP-54, CP-63, CP-65, CP-79, CP-117, CP-119 (7 casos) | Detectada | `AssertionError`: assert Decimal('0.00') == Decimal('44.80') |
| N65 | el fraccionado admite stock con decimales aunque sea por unidades (D-20) | CP-78 | CP-75, CP-78 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N66 | el fraccionado por peso no admite stock con decimales (D-20) | CP-78, CP-75 | CP-75, CP-78 (2 casos) | Detectada | `ValidationError`: {'cant_stock': ['La cantidad en stock debe ser un número entero.']} |
| N67 | el fraccionado por peso admite 3 decimales | CP-78 | CP-01, CP-75, CP-78 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| N68 | el guardado del fraccionado no recalcula el estado de stock | CP-74, CP-76, CP-120 | CP-74, CP-76, CP-120 (3 casos) | Detectada | `AssertionError`: assert 'Sin stock' == 'Stock ideal' |
| N69 | el fraccionado con stock puede quedar en 'Stock bajo' | CP-80 | CP-74, CP-76, CP-80, CP-120 (6 casos) | Detectada | `AssertionError`: assert Producto.Esta...ock.STOCK_BAJO == 'Stock ideal' |
| N70 | estado del empaquetado: con stock nunca es 'Stock ideal' | CP-49, CP-48 | CP-48, CP-49, CP-120 (5 casos) | Detectada | `AssertionError`: assert 'Stock bajo' == 'Stock ideal' |
| N71 | reposición: sin comparar con el stock anterior | CP-98 | CP-98 (2 casos) | Detectada | `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. |
| N72 | reposición: modificar() no la excluye (D-47) | CP-98 | CP-98 (2 casos) | Detectada | `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. |
| N73 | reposición: aviso inmediato, sin esperar la confirmación | CP-96, CP-99, CP-125 | CP-72, CP-96, CP-99, CP-125 (4 casos) | Detectada | `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. |
| N74 | reposición: aviso no robusto (la falla interrumpe) | CP-99 | CP-99 (1 caso) | Detectada | `RuntimeError`: Falla del módulo |
| N75 | reposición: igual al umbral cuenta como bajo | CP-97 | CP-97 (1 caso) | Detectada | `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. |
| N76 | reposición: el alta cuenta como disminución | CP-98 | CP-98 (1 caso) | Detectada | `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. |
| N77 | reposición: nunca se inicia | CP-96, CP-99 | CP-96, CP-99 (2 casos) | Detectada | `AssertionError`: Expected 'iniciar_reposicion_automatica' to be called once. Called 0 times. |
| N78 | lotes: se avisa aunque no sea expirable | CP-105 | CP-61, CP-64, CP-66, CP-76, CP-78, CP-98, CP-105 (9 casos) | Detectada | `AssertionError`: Expected 'solicitar_carga_de_lotes' to not have been called. Called 1 times. |
| N79 | lotes: el alta cuenta como cambio de stock | CP-105 | CP-52, CP-100, CP-103, CP-104, CP-105, CP-122, CP-123, CP-125, CP-126 (20 casos) | Detectada | error de preparación: `NotImplementedError`: Módulo de descuentos no implementado (DEP-07b). |
| N80 | lotes: se avisa aunque el stock no cambie | CP-105 | CP-105 (1 caso) | Detectada | `AssertionError`: Expected 'solicitar_carga_de_lotes' to not have been called. Called 1 times. |
| N81 | lotes: descontar stock al fraccionar no excluye los lotes del paquete | CP-105, CP-122 | CP-105, CP-122 (4 casos) | Detectada | `AssertionError`: Expected 'descontar_unidades_de_lotes' to not have been called. Called 1 times. |
| N82 | lotes: aumentar stock al fraccionar no excluye los lotes del fraccionado | CP-105, CP-122 | CP-105, CP-122 (4 casos) | Detectada | `AssertionError`: Expected 'solicitar_carga_de_lotes' to not have been called. Called 1 times. |
| N83 | lotes: el guardado del empaquetado no es atómico | CP-126 (protección acordada sin prueba directa) | — (0 casos) | **No detectada** | — |
| N84 | lotes: modificar() solo recarga ante errores de validación | CP-126 | CP-126 (4 casos) | Detectada | `AssertionError`: assert Decimal('60') == Decimal('40') |
| N85 | lotes: la disminución avisa el stock nuevo y no la diferencia | CP-104 | CP-104 (2 casos) | Detectada | `AssertionError`: expected call not found. |
| N86 | lotes: el guardado del fraccionado no es atómico | CP-126 | CP-126 (2 casos) | Detectada | `AssertionError`: assert Decimal('5.00') == Decimal('0') |
| N87 | lotes: un aumento no pide la carga (DEP-07b) | CP-103, CP-126 | CP-103, CP-126 (4 casos) | Detectada | `AssertionError`: Expected 'solicitar_carga_de_lotes' to be called once. Called 0 times. |
| N88 | lotes: una disminución no descuenta de los lotes (DEP-07d) | CP-104, CP-126 | CP-104, CP-126 (4 casos) | Detectada | `AssertionError`: Expected 'descontar_unidades_de_lotes' to be called once. Called 0 times. |
| N89 | el recálculo no actualiza ningún producto (CU-23) | CP-12, CP-13 | CP-12, CP-13, CP-116, CP-117 (5 casos) | Detectada | `AssertionError`: assert Decimal('2240.00') == Decimal('1500.00') |
| N90 | el recálculo incluye los productos con precio de compra 0 (D-19) | CP-13 | — (0 casos) | **No detectada** | — |
| N91 | con precio de compra 0 el precio de venta no es 0 (D-19) | CP-35, CP-36 | CP-13, CP-35, CP-36, CP-65 (4 casos) | Detectada | `AssertionError`: assert Decimal('0.01') == Decimal('0') |
| N92 | el fraccionado por unidades rechaza un stock entero válido (8) | CP-78 | CP-78 (1 caso) | Detectada | `ValidationError`: {'cant_stock': ['mutación']} |
| N93 | reposición: se inicia con cualquier disminución, aunque no quede bajo el umbral | CP-97 | CP-97 (2 casos) | Detectada | `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. |

---

## 5. Casos omitidos

Los 12 casos de integración (9 CP) están marcados como omitidos (D-52) porque los módulos de pedidos, proveedores, ventas y descuentos todavía no existen. No se pueden ejecutar, así que tampoco se los puede ver fallar. Su fase roja se hará cuando se implementen esos módulos. Lo que inventario hace en cada caso (llamar al punto de contacto con los datos correctos, deshacer la operación si falla) ya lo verifican, con los módulos simulados, los casos de la sección 3.

| CP | Caso | Qué verifica |
|---|---|---|
| CP-106 | `test_baja_con_pedido_pendiente` | Integración: baja con un pedido pendiente real |
| CP-107 | `test_baja_con_consulta_pendiente` | Integración: baja con una consulta pendiente real |
| CP-108 | `test_baja_con_reserva_pendiente` | Integración: baja con una reserva pendiente real |
| CP-109 | `test_baja_quita_el_producto_de_sus_descuentos` | Integración: la baja quita el producto de sus descuentos |
| CP-110 | `test_fraccionar_bajo_el_umbral_inicia_una_consulta` | Integración: fraccionar bajo el umbral crea una consulta automática |
| CP-111 | `test_alta_de_un_expirable_crea_su_descuento` | Integración: el alta de un expirable crea su descuento |
| CP-112 | `test_aumento_de_stock_pide_cargar_lotes` | Integración: un aumento de stock pide cargar lotes |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[False-False]` | Integración: fraccionar descuenta lotes y propone los del fraccionado |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[False-True]` | Integración: fraccionar descuenta lotes y propone los del fraccionado |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[True-False]` | Integración: fraccionar descuenta lotes y propone los del fraccionado |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[True-True]` | Integración: fraccionar descuenta lotes y propone los del fraccionado |
| CP-127 | `test_disminucion_de_stock_descuenta_de_los_lotes` | Integración: una disminución manual de stock descuenta de los lotes |

---

## 6. Hallazgos

### 6.1 Todos los casos fallan por su propio error

Los **290 casos** que pasan fallaron con al menos una mutación **de su propia regla**, y el error obtenido es el que corresponde a lo que verifican. Algunos ejemplos:

| Caso | Mutación | Error obtenido |
|---|---|---|
| CP-17 | N15: el nombre repetido se informa como error general (D-37) | `assert 'nombre' in {'__all__'}` |
| CP-65 | N19: modificar acepta un precio de compra vacío | `DID NOT RAISE ValidationError` |
| CP-118 | N12: redondeo bancario en lugar de comercial (D-68) | `assert Decimal('0.02') == Decimal('0.03')` |
| CP-119 | N14: lo mismo en el precio del fraccionado | `assert Decimal('0.02') == Decimal('0.03')` |
| CP-48 | N29: el guardado no recalcula el estado de stock | `assert 'Sin stock' == 'Stock ideal'` |
| CP-121 | N36 / N42: el error de la cantidad a fraccionar queda en otro campo | `assert 'cantidad_a_fraccionar' in {'cant_stock'}` |
| CP-121 | N50: se fracciona un producto dado de baja (D-75) | `DID NOT RAISE ValidationError` |
| CP-104 | N85: la disminución avisa el stock nuevo y no la diferencia | `expected call not found` |
| CP-126 | N87: un aumento no pide la carga de lotes | `DID NOT RAISE RuntimeError` (la falla simulada ya no ocurre) |
| CP-116 | N16: no se controla el máximo del precio de venta | `DataError: desbordamiento de campo numeric` (llega a la base) |

### 6.2 Mutaciones no detectadas que no son problemas de las pruebas

| Mutación | Por qué no se detecta | Situación |
|---|---|---|
| M92: con precio de compra 0 se aplica igual la fórmula (D-19) | **Equivalente:** 0 × factor = 0, el resultado no cambia (igual que en la verificación anterior). | Sin acción. La regla "precio 0 da venta 0" la detecta N91. |
| N90: el recálculo incluye los productos con precio de compra 0 | **Equivalente**, por el mismo motivo: recalcular un precio 0 da 0. | Sin acción. Que el recálculo actualice los demás productos lo detectan N02 y N89 (CP-12, CP-13). |
| M93: `save()` no convierte un precio de compra vacío en 0 (D-63) | `crear()` descarta los vacíos antes de guardar y `modificar()` los rechaza antes (D-63). Ninguna operación llega a esa línea con un vacío. | **Protección acordada sin prueba directa** (IMPL-016). |
| N83: el guardado del empaquetado no es atómico | Toda operación que guarda un empaquetado ya tiene su propia transacción. | **Protección acordada sin prueba directa** (IMPL-027). |

### 6.3 Problemas encontrados

No se corrigieron durante la verificación. El autor aprobó la solución propuesta para ambos (sección 8).

**Hallazgo 1. Ningún caso usa exactamente el precio de venta máximo (N18).** *Corregido (sección 8).*
- **Qué pasó:** se cambió el control para que también rechace un precio de venta **igual** al máximo (9.999.999.999,99, D-59), y ninguna prueba falló.
- **Por qué:** los casos válidos de CP-114 (9.999.999.998,00) y CP-116 (9.999.999.999,00) quedan por debajo del máximo, no en él. El borde exacto no se prueba.
- **Consecuencia:** si el control pasara a usar `>=`, se rechazaría el precio máximo que el MR admite y ninguna prueba lo notaría.
- **Posible corrección:** un caso válido con precio de venta exactamente 9.999.999.999,99. Por ejemplo, ajustar los datos de CP-114 o CP-116 para que el resultado caiga justo en el máximo.

**Hallazgo 2. Ningún caso fracciona todo el stock (N39).** *Corregido (sección 8).*
- **Qué pasó:** se cambió el control de `descontar_stock()` para que también rechace una cantidad **igual** al stock, y ninguna prueba falló.
- **Por qué:** CP-72 y CP-120 fraccionan parte del stock (35 y 3 de 40). Los casos inválidos de CP-73 y CP-121 usan 41. Fraccionar exactamente los 40 paquetes, que es válido, no se prueba.
- **Consecuencia:** si el control pasara a usar `>=`, no se podría fraccionar el último paquete y ninguna prueba lo notaría.
- **Posible corrección:** agregar a CP-72 (o a CP-120) un caso que fraccione todo el stock: 40 → 0, con estado "Sin stock".

---

## 7. Conclusión

- **Los 290 casos que pasan fallan por su propio error** cuando se rompe la regla que verifican. Su verde no depende de que existan las operaciones, sino de que cada regla se cumpla.
- **189 de las 195 mutaciones se detectan.** De las 6 que no:
  - dos son equivalentes (no cambian el resultado);
  - dos son protecciones ya acordadas sin prueba directa (D-63 e IMPL-027);
  - dos eran bordes válidos sin caso de prueba (hallazgos 1 y 2), que ya se corrigieron (sección 8).
- **Los 12 casos de integración** no se pueden ejecutar hasta que existan los otros módulos. Su fase roja queda pendiente.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto):
- `mutacion2/mutaciones.py` y `mutacion2/mutaciones_extra.py` (catálogo anterior corregido);
- `mutacion2/mutaciones_nuevas.py` (N01 a N93);
- `mutacion2/catalogo.py` (ajustes de los CP esperados);
- `mutacion2/ejecutar.py` (ejecutor);
- `mutacion2/res_*.xml` (resultado de cada mutación).

---

## 8. Correcciones aprobadas por el autor y nueva verificación

### 8.1 Cambios en las pruebas (IMPL-030)

| CP | Cambio | Hallazgo |
|---|---|---|
| CP-114 | Los pasos indican la ganancia de la fórmula. Se agregó el paso 4: con factor 101 (IVA 21 %, ganancia 9.979 %) y precio de compra 99.009.900,99, el precio de venta es exactamente 9.999.999.999,99 y el alta se registra. Con el factor 200 de los otros pasos, ningún precio de compra da exactamente el máximo. | 1 |
| CP-72 | Se agregó el paso 2: descontar los 40 paquetes (todo el stock). Devuelve 4000 unidades, y el producto queda con stock 0 y estado "Sin stock". | 2 |

### 8.2 Verificación después de los cambios

- **Proyecto** ([fase verde 18](Pruebas_FVerde_Inventario_18.md)): pasan **292** casos (los 290 de antes más los 2 nuevos), no falla ninguno y hay 12 omitidos.
- **Copia:** se repitieron las dos mutaciones con las pruebas nuevas.

| Mutación | Regla | Casos que la detectan ahora | Error |
|---|---|---|---|
| N18 | Rechazar el precio de venta igual al máximo | CP-114 (paso 4) | `ValidationError` en `precio_compra` (el alta se rechaza) |
| N39 | Rechazar descontar una cantidad igual al stock | CP-72 (paso 2) | `ValidationError` en `cantidad_a_fraccionar` |

En ambos casos falla solo el caso nuevo: pasan los otros 291 casos y se omiten 12.

**Resultado:** los dos hallazgos quedan cubiertos. Quedan sin detectar solo las dos mutaciones equivalentes (M92, N90) y las dos protecciones acordadas sin prueba directa (M93, N83).
