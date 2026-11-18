# Pruebas: verificación por mutación, Inventario, ejecución 1

| | |
|---|---|
| **Fecha** | 11/10/2026 |
| **Nombre anterior** | `Pruebas_FRoja_Extra.md` (renombrado el 16/10/2026) |
| **Módulo** | Gestión de inventario (modelos) |
| **Pruebas** | `apps/inventario/tests/test_models.py`: los 155 casos (68 CP) que pasaron en la [fase verde 3](Pruebas_FVerde_Inventario_3.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Pedido por** | Autor del proyecto (11/10/2026) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

**Por qué se hace.** En TDD, cada prueba debe fallar primero *por la razón correcta* antes de pasar. Hasta la fase roja 5, las pruebas del alta y de la baja de productos fallaban porque `ProductoEmpaquetado.crear()` todavía no existía. Ese rojo no demuestra que cada prueba detecte el error que dice verificar. Además, parte del modelo (campos, validadores, restricciones) ya existía antes de reescribir las pruebas. Esta verificación comprueba, después de implementar, que cada prueba que pasa **falla cuando se rompe la regla que verifica**.

**Método: pruebas de mutación.**
1. Se copió el proyecto al área temporal de trabajo, sin `venv`, `.git` ni `docs`. La copia usa su propia base de datos de prueba (`test_gamagestion_mutacion`), así que no comparte ni la base temporal de las pruebas del proyecto real.
2. Se armó un catálogo de **mutaciones**. Cada una altera **una sola regla** de `apps/inventario/models.py` en la copia: cambia un largo, quita un control, invierte una comparación, quita una llamada a otro módulo, etc.
3. Para cada mutación se corrieron las pruebas de modelos y se registró cuáles de los 155 casos que pasaban **pasaron a fallar**, y con qué error. Después se restauró el archivo original de la copia.
4. Primero se corrieron 93 mutaciones que hacen al modelo **más permisivo**: quitan un control, amplían un límite, etc. Al cruzar los resultados, 18 casos solo fallaban con mutaciones generales, de las que rompen la preparación de todas las pruebas, y no con una de su propia regla. La mayoría verifican que un valor **válido** se acepta, y para eso hace falta la mutación inversa. Se agregaron 9 mutaciones complementarias (M94 a M102): validaciones **demasiado estrictas** que rechazan esos valores válidos, y tres reglas de rechazo que no se habían cubierto.
5. Se usó `--no-migrations`: la base de prueba se arma directamente desde el modelo mutado. Así, también las restricciones de la base (CHECK, UNIQUE, NOT NULL) reflejan la mutación. La línea base de la copia con esta opción dio el mismo resultado que el proyecto real: 155 casos pasan.

**Cómo se lee el resultado.**
- **Mutación detectada:** al menos una prueba falló. Si fallaron las pruebas que, según la documentación, verifican esa regla, la regla está cubierta.
- **Mutación no detectada:** ninguna prueba que pasa la notó. O la regla no tiene todavía una prueba que pase, o la prueba existente no es capaz de detectar ese error.
- **Caso detectado:** el caso falló con al menos una mutación de su regla. Es decir, se lo vio fallar por una razón propia y no por la falta de una operación.

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_models.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Mutaciones ejecutadas | **102** |
| Detectadas por al menos una prueba | **97** |
| No detectadas | **5** |
| Casos verificados (los que pasaban) | **155** (68 CP) |
| Casos que fallaron con al menos una mutación | **155** |
| Casos que no fallaron con ninguna mutación | **0** |

---

## 3. Resultado por mutación

| Mutación | Regla alterada | CP que deberían detectarla | CP que la detectaron | Resultado | Error de ejemplo |
|---|---|---|---|---|---|
| M01 | cod_producto con 21 caracteres en lugar de 20 | CP-01 | CP-01 (1 casos) | Detectada | `AssertionError`: Producto.cod_producto.max_length |
| M02 | nombre del producto con 101 caracteres en lugar de 100 | CP-01, CP-41 | CP-01, CP-41 (2 casos) | Detectada | `AssertionError`: Producto.nombre.max_length |
| M03 | precio_venta decimal(10,2) en lugar de (12,2) | CP-01 | CP-01, CP-46 (2 casos) | Detectada | `AssertionError`: Producto.precio_venta.max_digits |
| M04 | Producto.baja por defecto verdadero | CP-01, CP-33, CP-53 | CP-01, CP-21, CP-22, CP-33, CP-53, CP-81, CP-82, CP-83, CP-88, CP-89, CP-90, CP-91 y 3 CP más (24 casos) | Detectada | `AssertionError`: Producto.baja.default |
| M05 | cant_stock decimal(12,2) en lugar de (10,2) | CP-01 | CP-01 (1 casos) | Detectada | `AssertionError`: Producto.cant_stock.max_digits |
| M06 | estado_stock de 30 caracteres en lugar de 20 | CP-01 | CP-01 (1 casos) | Detectada | `AssertionError`: Producto.estado_stock.max_length |
| M07 | precio_compra decimal(12,2) en lugar de (10,2) | CP-02, CP-46 | CP-02, CP-46 (2 casos) | Detectada | `AssertionError`: ProductoEmpaquetado.precio_compra.max_digits |
| M08 | cant_paquete con 3 decimales en lugar de 2 | CP-02, CP-43 | CP-02, CP-43 (2 casos) | Detectada | `AssertionError`: ProductoEmpaquetado.cant_paquete.decimal_places |
| M09 | datos obligatorios del producto pasan a opcionales | CP-01, CP-38, CP-87 | CP-01, CP-02, CP-38, CP-39, CP-42, CP-56, CP-87 (14 casos) | Detectada | `AssertionError`: Producto.cod_producto.null |
| M10 | producto_origen deja de ser uno a uno | CP-03, CP-60 | CP-03, CP-21, CP-22, CP-33, CP-34, CP-35, CP-37, CP-39, CP-40, CP-41, CP-42, CP-43 y 33 CP más (75 casos) | Detectada | `AssertionError`: ProductoFraccionado.producto_origen.one_to_one |
| M11 | el fraccionado tiene umbral mínimo | CP-03 | CP-03 (1 casos) | Detectada | `Failed`: DID NOT RAISE FieldDoesNotExist |
| M12 | nombre de las clasificaciones con 31 caracteres | CP-04, CP-16 | CP-04, CP-16 (8 casos) | Detectada | `AssertionError`: Marca.nombre.max_length |
| M13 | nombre de las clasificaciones puede quedar vacío | CP-16 | CP-16 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M14 | clasificaciones dadas de baja por defecto | CP-04, CP-15 | CP-04, CP-15, CP-18, CP-19, CP-20, CP-21, CP-22, CP-24, CP-31, CP-32, CP-95 (35 casos) | Detectada | `AssertionError`: Marca.baja.default |
| M15 | categoría padre obligatoria | CP-04, CP-23 | CP-04, CP-15, CP-16, CP-18, CP-19, CP-20, CP-21, CP-22, CP-23, CP-24, CP-25, CP-26 y 49 CP más (125 casos) | Detectada | `AssertionError`: Categoria.padre.null |
| M16 | IVA puede ser nulo | CP-05 | CP-05 (1 casos) | Detectada | `AssertionError`: FormulaCalculo.iva.null |
| M17 | obtener_formula crea una fórmula nueva cada vez | CP-06 | CP-06 (1 casos) | Detectada | `assert 1 == 2`:  |
| M18 | IVA por defecto 22 en lugar de 21 | CP-07, CP-34 | CP-07, CP-34, CP-54 (3 casos) | Detectada | `assert 22 == 21`:  |
| M19 | ganancia por defecto 100 en lugar de 103 | CP-07, CP-34 | CP-07, CP-34, CP-54 (3 casos) | Detectada | `assert 100 == 103`:  |
| M20 | la base acepta IVA 0 y 100 | CP-14 | CP-14 (2 casos) | Detectada | `Failed`: DID NOT RAISE IntegrityError |
| M21 | la base acepta ganancia 0 | CP-14 | CP-14 (1 casos) | Detectada | `Failed`: DID NOT RAISE IntegrityError |
| M22 | factor de la fórmula sin el 100 % | CP-34, CP-54 | CP-34, CP-54 (2 casos) | Detectada | `AssertionError`: assert Decimal('1240.00') == Decimal('2240.00') |
| M23 | unicidad también entre dadas de baja (D-16) | CP-18 | CP-18 (4 casos) | Detectada | `django.core.exceptions.ValidationError`: {'__all__': ['Ya existe una categoría con ese nombre.']} |
| M24 | la base distingue mayúsculas en la unicidad | CP-19, CP-32 | CP-19, CP-32 (5 casos) | Detectada | `Failed`: DID NOT RAISE IntegrityError |
| M25 | la baja de una clasificación no la marca como dada de baja | CP-18, CP-20, CP-22, CP-31, CP-95 | CP-18, CP-20, CP-22, CP-31, CP-95 (17 casos) | Detectada | `django.core.exceptions.ValidationError`: {'__all__': ['Ya existe una categoría con ese nombre.']} |
| M26 | la baja de una clasificación no controla los productos activos | CP-21 | CP-21 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M27 | los productos dados de baja cuentan como asignados (D-14) | CP-22 | CP-22 (4 casos) | Detectada | `assert <ProductoEmpaquetado`: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>] |
| M28 | dar de baja una clasificación ya dada de baja no se rechaza (D-49) | CP-95 | CP-95 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M29 | subcategorías activas devuelve las dadas de baja | CP-24, CP-31 | CP-24, CP-31 (2 casos) | Detectada | `assert [] == [<Categoria`: Manuales>] |
| M30 | la baja de una categoría no controla sus subcategorías (D-17) | CP-31 | CP-31 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M31 | una subcategoría puede llamarse como su padre | CP-26 | CP-26 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M32 | la comparación con el padre distingue mayúsculas | CP-26 | CP-26 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M33 | profundidad máxima de 4 niveles en lugar de 3 | CP-25 | CP-25 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M34 | la unicidad de las raíces se aplica a todas las categorías | CP-27, CP-29 | CP-27, CP-29 (2 casos) | Detectada | `django.core.exceptions.ValidationError`: {'__all__': ['Ya existe una categoría con ese nombre.']} |
| M35 | el código acepta cualquier carácter (D-21) | CP-39, CP-58 | CP-39, CP-58 (9 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M36 | el código puede quedar vacío | CP-39 | CP-38, CP-39, CP-56 (3 casos) | Detectada | `django.db.utils.IntegrityError`: el valor nulo en la columna «cod_producto» de la relación «inventario_producto» viola la restricción “not-null” |
| M37 | el código no es único | CP-01, CP-40, CP-57, CP-86 | CP-01, CP-40, CP-57, CP-86 (5 casos) | Detectada | `AssertionError`: Producto.cod_producto.unique |
| M38 | tipo de medición sin lista de valores | CP-42 | CP-42 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M39 | tipo de medición guarda los valores viejos | CP-33, CP-42 | CP-21, CP-22, CP-33, CP-34, CP-35, CP-37, CP-39, CP-40, CP-41, CP-42, CP-43, CP-44 y 32 CP más (75 casos) | Detectada | `django.core.exceptions.ValidationError`: {'tipo_medicion': ["El valor 'Unidades' no es una opción válida."]} |
| M40 | estado de stock guarda los valores viejos | CP-48, CP-53 | CP-48, CP-53 (4 casos) | Detectada | `AssertionError`: assert 'stock_ideal' == 'Stock ideal' |
| M41 | tipo de producto guarda los valores viejos | CP-33, CP-53 | CP-33, CP-53 (2 casos) | Detectada | `AssertionError`: assert 'empaquetado' == 'Empaquetado' |
| M42 | el fraccionado se registra como empaquetado | CP-53 | CP-53 (1 casos) | Detectada | `AssertionError`: assert 'Empaquetado' == 'Fraccionado' |
| M43 | contenido por paquete acepta 0 | CP-43, CP-85 | CP-43, CP-85 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M44 | contenido por unidades acepta decimales | CP-43 | CP-43 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M45 | cantidad de reposición acepta 0 | CP-44, CP-85 | CP-44, CP-85 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M46 | save() no controla decimales en campos enteros (D-60) | CP-44, CP-47 | CP-44, CP-47 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M47 | cantidad en stock acepta negativos | CP-45, CP-85 | CP-45, CP-85 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M48 | Producto.clean no controla que el stock sea entero | CP-45, CP-84 | CP-45, CP-84 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M49 | el empaquetado admite stock con decimales (D-20) | CP-45, CP-84 | CP-45, CP-84 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M50 | precio de compra acepta negativos | CP-46, CP-85 | CP-46, CP-85 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M51 | umbral mínimo acepta negativos | CP-47 | CP-47 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M52 | precio de venta máximo menor (D-59) | CP-46 | CP-46 (1 casos) | Detectada | `django.core.exceptions.ValidationError`: {'precio_compra': ['Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).']} |
| M53 | crear() deja pasar los opcionales vacíos como nulos | CP-37 | CP-37 (1 casos) | Detectada | `django.core.exceptions.ValidationError`: {'cant_stock': ['Este campo no puede ser nulo.'], 'umbral_minimo': ['Este campo no puede ser nulo.'], 'cant_reposicion': ['Este campo no pue… |
| M54 | umbral por defecto 31 en lugar de 30 | CP-37 | CP-37 (1 casos) | Detectada | `assert 31 == 30`:  |
| M55 | reposición por defecto 51 en lugar de 50 | CP-37 | CP-37 (1 casos) | Detectada | `assert 51 == 50`:  |
| M56 | stock por defecto 1 en lugar de 0 | CP-37 | CP-37 (1 casos) | Detectada | `AssertionError`: assert Decimal('1.00') == Decimal('0') |
| M57 | precio de compra por defecto 1 en lugar de 0 | CP-35 | CP-35 (1 casos) | Detectada | `AssertionError`: assert Decimal('1.00') == Decimal('0') |
| M58 | crear() ignora la cantidad de reposición cargada | CP-33, CP-44 | CP-33, CP-44 (5 casos) | Detectada | `AssertionError`: cant_reposicion |
| M59 | estado: stock 0 no es 'Sin stock' | CP-48 | CP-48 (1 casos) | Detectada | `AssertionError`: assert 'Stock bajo' == 'Sin stock' |
| M60 | estado: comparación con el umbral invertida | CP-48 | CP-48 (2 casos) | Detectada | `AssertionError`: assert 'Stock bajo' == 'Stock ideal' |
| M61 | estado: igual al umbral es 'Stock bajo' (D-11) | (ninguno de los que pasan; CP-49 pendiente) | — (0 casos) | **No detectada** | — |
| M62 | precio del fraccionado desde el precio de compra (D-29) | CP-54 | CP-54 (1 casos) | Detectada | `AssertionError`: assert Decimal('10.00') == Decimal('22.40') |
| M63 | sufijo del nombre del fraccionado distinto | CP-51, CP-59 | CP-51, CP-59 (2 casos) | Detectada | `AssertionError`: assert 'Caja de clav...adas a granel' == 'Caja de clav...as - a granel' |
| M64 | el fraccionado arranca con stock 1 | CP-53 | CP-53 (1 casos) | Detectada | `AssertionError`: assert Decimal('1.00') == Decimal('0') |
| M65 | el fraccionado no hereda la marca | CP-52 | CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-59, CP-60, CP-81, CP-83, CP-86, CP-91 y 5 CP más (22 casos) | Detectada | `django.core.exceptions.ValidationError`: {'marca': ['Este campo no puede ser nulo.']} |
| M66 | el fraccionado no hereda si es expirable | CP-52 | — (0 casos) | **No detectada** | — |
| M67 | estado del fraccionado siempre 'Stock ideal' | CP-53 | CP-53 (1 casos) | Detectada | `AssertionError`: assert 'Stock ideal' == 'Sin stock' |
| M68 | se acepta código de fraccionado en un producto no fraccionable (D-57) | CP-113 | CP-113 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M69 | el error del código del fraccionado queda en cod_producto | CP-56, CP-57, CP-58 | CP-56, CP-57, CP-58 (5 casos) | Detectada | `AssertionError`: assert 'cod_fraccionable' in {'cod_producto'} |
| M70 | crear() sin transacción | CP-56, CP-57, CP-102 | CP-56, CP-57, CP-102 (3 casos) | Detectada | `assert not True`:  |
| M71 | crear() siempre crea el fraccionado | CP-55 | CP-21, CP-22, CP-33, CP-34, CP-35, CP-37, CP-39, CP-41, CP-42, CP-43, CP-44, CP-45 y 14 CP más (49 casos) | Detectada | `django.core.exceptions.ValidationError`: {'producto_origen': ['El paquete de origen debe estar marcado como fraccionable.'], 'cod_fraccionable': ['Este campo no puede ser nulo.']} |
| M72 | crear() nunca crea el fraccionado | CP-50 | CP-40, CP-50, CP-51, CP-52, CP-53, CP-54, CP-56, CP-57, CP-58, CP-59, CP-60, CP-81 y 5 CP más (23 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M73 | no se pide el descuento por expiración del paquete | CP-100 | CP-100 (2 casos) | Detectada | `AssertionError`: assert 1 == 2 |
| M74 | no se pide el descuento por expiración del fraccionado | CP-100 | CP-100 (2 casos) | Detectada | `AssertionError`: assert 1 == 2 |
| M75 | se pide el descuento aunque no sea expirable | CP-101 | CP-21, CP-22, CP-33, CP-34, CP-35, CP-37, CP-39, CP-40, CP-41, CP-42, CP-43, CP-44 y 28 CP más (67 casos) | Detectada | `NotImplementedError`: Módulo de descuentos no implementado (DEP-07a). |
| M76 | la baja del paquete no da de baja al fraccionado (D-30) | CP-81, CP-92 | CP-81, CP-92 (2 casos) | Detectada | `assert False is True`:  |
| M77 | la baja del paquete no lo marca como dado de baja | CP-22, CP-81, CP-82, CP-94 | CP-22, CP-81, CP-82, CP-92, CP-94 (8 casos) | Detectada | `assert <ProductoEmpaquetado`: TOR001 — Caja de tornillos 6x40> not in [<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>] |
| M78 | no se consultan pedidos pendientes (DEP-01) | CP-88 | CP-88, CP-92, CP-93 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M79 | no se consultan consultas pendientes (DEP-02) | CP-89 | CP-89, CP-92, CP-93 (3 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M80 | no se consultan reservas del paquete (DEP-03) | CP-90, CP-92 | CP-90, CP-92 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M81 | no se consultan reservas del fraccionado (D-51) | CP-91, CP-92 | CP-91, CP-92 (2 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M82 | a pedidos también se le pregunta por el fraccionado (D-51) | CP-92 | CP-92 (1 casos) | Detectada | `AssertionError`: Expected 'producto_en_pedido_pendiente' to be called once. Called 2 times. |
| M83 | a consultas también se le pregunta por el fraccionado (D-51) | CP-92 | CP-92 (1 casos) | Detectada | `AssertionError`: Expected 'producto_en_consulta_pendiente' to be called once. Called 2 times. |
| M84 | no se avisa a descuentos la baja del paquete (DEP-04) | CP-92 | CP-92 (1 casos) | Detectada | `AssertionError`: assert 1 == 2 |
| M85 | no se avisa a descuentos la baja del fraccionado (DEP-04) | CP-92 | CP-92 (1 casos) | Detectada | `AssertionError`: assert 1 == 2 |
| M86 | se modifica antes de consultar a los otros módulos (D-44) | CP-88, CP-89, CP-90, CP-91, CP-93 | CP-88, CP-89, CP-90, CP-91, CP-93 (8 casos) | Detectada | `assert True is False`:  |
| M87 | la baja del paquete sin transacción (D-48) | CP-93 | CP-93 (1 casos) | Detectada | `assert True is False`:  |
| M88 | dar de baja un paquete ya dado de baja no se rechaza (D-49) | CP-94 | CP-94 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M89 | el fraccionado se puede dar de baja por separado (D-50) | CP-83 | CP-83 (1 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M90 | dar de baja un fraccionado ya dado de baja no se rechaza (D-49) | (sin caso específico) | — (0 casos) | **No detectada** | — |
| M91 | el precio de venta no se redondea a centavos (D-13) | (CP-09, pendiente) | CP-22, CP-81, CP-82, CP-92, CP-93, CP-94 (9 casos) | Detectada | `django.core.exceptions.ValidationError`: {'precio_venta': ['Asegúrese de que no existan mas de 2 lugares decimales.']} |
| M92 | con precio de compra 0 se aplica igual la fórmula (D-19) | (CP-13/CP-36, pendientes) | — (0 casos) | **No detectada** | — |
| M93 | save() no convierte un precio de compra nulo en 0 (D-01) | (CP-36, pendiente) | — (0 casos) | **No detectada** | — |
| M94 | rechaza códigos válidos (TOR001, 7791234567890, a1) | CP-39 | CP-21, CP-22, CP-33, CP-34, CP-35, CP-37, CP-39, CP-41, CP-42, CP-43, CP-44, CP-45 y 20 CP más (59 casos) | Detectada | `django.core.exceptions.ValidationError`: {'cod_producto': ['mutación']} |
| M95 | rechaza contenidos válidos (1, 50, 0,25, 25) | CP-43 | CP-43, CP-54, CP-60 (6 casos) | Detectada | `django.core.exceptions.ValidationError`: {'cant_paquete': ['mutación']} |
| M96 | rechaza la reposición válida 50 | CP-44 | CP-37, CP-44 (2 casos) | Detectada | `django.core.exceptions.ValidationError`: {'cant_reposicion': ['mutación']} |
| M97 | rechaza stocks válidos del empaquetado (0, 15, 12) | CP-45 | CP-37, CP-45, CP-48, CP-54, CP-60 (7 casos) | Detectada | `django.core.exceptions.ValidationError`: {'cant_stock': ['mutación']} |
| M98 | rechaza precios de compra válidos (0,01, 1500,50) | CP-46 | CP-46 (2 casos) | Detectada | `django.core.exceptions.ValidationError`: {'precio_compra': ['mutación']} |
| M99 | rechaza umbrales válidos (0, 30) | CP-47 | CP-37, CP-47 (3 casos) | Detectada | `django.core.exceptions.ValidationError`: {'umbral_minimo': ['mutación']} |
| M100 | contenido por paquete acepta negativos | CP-43 | CP-43, CP-85 (4 casos) | Detectada | `Failed`: DID NOT RAISE ValidationError |
| M101 | precio de compra acepta 3 decimales | CP-46 | CP-02, CP-46 (3 casos) | Detectada | `AssertionError`: ProductoEmpaquetado.precio_compra.decimal_places |
| M102 | tipo de medición puede quedar vacío | CP-42 | CP-38, CP-42 (2 casos) | Detectada | `django.db.utils.IntegrityError`: el valor nulo en la columna «tipo_medicion» de la relación «inventario_producto» viola la restricción “not-null” |

---

## 4. Resultado por caso de prueba

Cada uno de los 155 casos que pasaron en la fase verde 3, con las mutaciones que lo hicieron fallar y un ejemplo del error que dio.

| CP | Caso | Mutaciones que lo detectan | Ejemplo del error |
|---|---|---|---|
| CP-01 | `test_atributos_de_producto` | M01, M02, M03, M04, M05, M06, M09, M37 | M01: `AssertionError` Producto.cod_producto.max_length |
| CP-02 | `test_atributos_de_producto_empaquetado` | M07, M08, M09, M101 | M07: `AssertionError` ProductoEmpaquetado.precio_compra.max_digits |
| CP-03 | `test_atributos_de_producto_fraccionado` | M10, M11 | M10: `AssertionError` ProductoFraccionado.producto_origen.one_to_one |
| CP-04 | `test_atributos_de_las_clasificaciones[Categoria]` | M12, M14, M15 | M12: `AssertionError` Categoria.nombre.max_length |
| CP-04 | `test_atributos_de_las_clasificaciones[Marca]` | M12, M14 | M12: `AssertionError` Marca.nombre.max_length |
| CP-04 | `test_atributos_de_las_clasificaciones[Modelo]` | M12, M14 | M12: `AssertionError` Modelo.nombre.max_length |
| CP-04 | `test_atributos_de_las_clasificaciones[Tamano]` | M12, M14 | M12: `AssertionError` Tamano.nombre.max_length |
| CP-05 | `test_atributos_de_la_formula` | M16 | M16: `AssertionError` FormulaCalculo.iva.null |
| CP-06 | `test_vigente_devuelve_siempre_la_misma_formula` | M17 | M17: `assert 1 == 2`  |
| CP-07 | `test_valores_por_defecto` | M18, M19 | M18: `assert 22 == 21`  |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[ganancia-0]` | M21 | M21: `Failed` DID NOT RAISE IntegrityError |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[iva-0]` | M20 | M20: `Failed` DID NOT RAISE IntegrityError |
| CP-14 | `test_la_base_rechaza_valores_fuera_de_rango[iva-100]` | M20 | M20: `Failed` DID NOT RAISE IntegrityError |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Categoria]` | M14, M15 | M14: `assert True is False`  |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Marca]` | M14 | M14: `assert True is False`  |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Modelo]` | M14 | M14: `assert True is False`  |
| CP-15 | `test_crear_registra_la_clasificacion_activa[Tamano]` | M14 | M14: `assert True is False`  |
| CP-16 | `test_largo_del_nombre[Categoria]` | M12, M13, M15 | M12: `Failed` DID NOT RAISE ValidationError |
| CP-16 | `test_largo_del_nombre[Marca]` | M12, M13 | M12: `Failed` DID NOT RAISE ValidationError |
| CP-16 | `test_largo_del_nombre[Modelo]` | M12, M13 | M12: `Failed` DID NOT RAISE ValidationError |
| CP-16 | `test_largo_del_nombre[Tamano]` | M12, M13 | M12: `Failed` DID NOT RAISE ValidationError |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Categoria]` | M14, M15, M23, M25 | M14: `django.core.exceptions.ValidationError` ['La categoría ya está dada de baja.'] |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Marca]` | M14, M23, M25 | M14: `django.core.exceptions.ValidationError` ['La marca ya está dada de baja.'] |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Modelo]` | M14, M23, M25 | M14: `django.core.exceptions.ValidationError` ['El modelo ya está dado de baja.'] |
| CP-18 | `test_nombre_dado_de_baja_puede_reutilizarse[Tamano]` | M14, M23, M25 | M14: `django.core.exceptions.ValidationError` ['El tamaño ya está dado de baja.'] |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Categoria]` | M14, M15, M24 | M14: `Failed` DID NOT RAISE IntegrityError |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Marca]` | M14, M24 | M14: `Failed` DID NOT RAISE IntegrityError |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Modelo]` | M14, M24 | M14: `Failed` DID NOT RAISE IntegrityError |
| CP-19 | `test_la_base_rechaza_nombres_repetidos_entre_activas[Tamano]` | M14, M24 | M14: `Failed` DID NOT RAISE IntegrityError |
| CP-20 | `test_dar_baja_sin_productos_asignados[Categoria]` | M14, M15, M25 | M14: `django.core.exceptions.ValidationError` ['La categoría ya está dada de baja.'] |
| CP-20 | `test_dar_baja_sin_productos_asignados[Marca]` | M14, M25 | M14: `django.core.exceptions.ValidationError` ['La marca ya está dada de baja.'] |
| CP-20 | `test_dar_baja_sin_productos_asignados[Modelo]` | M14, M25 | M14: `django.core.exceptions.ValidationError` ['El modelo ya está dado de baja.'] |
| CP-20 | `test_dar_baja_sin_productos_asignados[Tamano]` | M14, M25 | M14: `django.core.exceptions.ValidationError` ['El tamaño ya está dado de baja.'] |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[categoria]` | M04, M10, M14, M15, M26, M39, M71, M75, M94 | M04: `Failed` DID NOT RAISE ValidationError |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[marca]` | M04, M10, M14, M15, M26, M39, M71, M75, M94 | M04: `Failed` DID NOT RAISE ValidationError |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[modelo]` | M04, M10, M14, M15, M26, M39, M71, M75, M94 | M04: `Failed` DID NOT RAISE ValidationError |
| CP-21 | `test_dar_baja_con_un_producto_activo_asignado[tamano]` | M04, M10, M14, M15, M26, M39, M71, M75, M94 | M04: `Failed` DID NOT RAISE ValidationError |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[categoria]` | M04, M10, M14, M15, M25, M27, M39, M71, M75, M77, M91, M94 | M04: `assert <ProductoEmpaquetado` TOR001 — Caja de tornillos 6x40> in [] |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[marca]` | M04, M10, M14, M15, M25, M27, M39, M71, M75, M77, M91, M94 | M04: `assert <ProductoEmpaquetado` TOR001 — Caja de tornillos 6x40> in [] |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[modelo]` | M04, M10, M14, M15, M25, M27, M39, M71, M75, M77, M91, M94 | M04: `assert <ProductoEmpaquetado` TOR001 — Caja de tornillos 6x40> in [] |
| CP-22 | `test_productos_dados_de_baja_no_cuentan_como_asignados[tamano]` | M04, M10, M14, M15, M25, M27, M39, M71, M75, M77, M91, M94 | M04: `assert <ProductoEmpaquetado` TOR001 — Caja de tornillos 6x40> in [] |
| CP-23 | `test_crear_sin_padre_es_categoria_raiz` | M15 | M15: `apps.inventario.models.Categoria.padre.RelatedObjectDoesNotExist` Categoria has no padre. |
| CP-24 | `test_crear_con_padre_es_subcategoria` | M14, M15, M29 | M14: `assert [] == [<Categoria` Manuales>] |
| CP-25 | `test_profundidad_maxima` | M15, M33 | M15: `apps.inventario.models.Categoria.padre.RelatedObjectDoesNotExist` Categoria has no padre. |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[HERRAMIENTAS]` | M15, M31, M32 | M15: `apps.inventario.models.Categoria.padre.RelatedObjectDoesNotExist` Categoria has no padre. |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[Herramientas]` | M15, M31 | M15: `apps.inventario.models.Categoria.padre.RelatedObjectDoesNotExist` Categoria has no padre. |
| CP-26 | `test_subcategoria_no_puede_llamarse_como_su_padre[herramientas]` | M15, M31, M32 | M15: `apps.inventario.models.Categoria.padre.RelatedObjectDoesNotExist` Categoria has no padre. |
| CP-27 | `test_subcategoria_puede_llamarse_como_otra_categoria_raiz` | M15, M34 | M15: `apps.inventario.models.Categoria.padre.RelatedObjectDoesNotExist` Categoria has no padre. |
| CP-29 | `test_subcategorias_de_padres_distintos_pueden_repetir_nombre` | M15, M34 | M15: `apps.inventario.models.Categoria.padre.RelatedObjectDoesNotExist` Categoria has no padre. |
| CP-31 | `test_dar_baja_con_subcategorias` | M14, M15, M25, M29, M30 | M14: `assert True is False`  |
| CP-32 | `test_la_base_rechaza_subcategorias_hermanas_repetidas` | M14, M15, M24 | M14: `Failed` DID NOT RAISE IntegrityError |
| CP-33 | `test_alta_registra_los_datos_ingresados` | M04, M10, M15, M39, M41, M58, M71, M75, M94 | M04: `assert True is False`  |
| CP-34 | `test_alta_calcula_el_precio_de_venta` | M10, M15, M18, M19, M22, M39, M71, M75, M94 | M18: `AssertionError` assert Decimal('2250.00') == Decimal('2240.00') |
| CP-35 | `test_alta_sin_precio_de_compra` | M10, M15, M39, M57, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-37 | `test_valores_por_defecto_de_los_datos_opcionales` | M10, M15, M39, M53, M54, M55, M56, M71, M75, M94, M96, M97, M99 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-38 | `test_alta_sin_un_dato_obligatorio[cant_paquete]` | M09, M15 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-38 | `test_alta_sin_un_dato_obligatorio[categoria]` | M09, M15 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-38 | `test_alta_sin_un_dato_obligatorio[cod_producto]` | M09, M15, M36 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-38 | `test_alta_sin_un_dato_obligatorio[marca]` | M09, M15 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-38 | `test_alta_sin_un_dato_obligatorio[modelo]` | M09, M15 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-38 | `test_alta_sin_un_dato_obligatorio[nombre]` | M09, M15 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-38 | `test_alta_sin_un_dato_obligatorio[tamano]` | M09, M15 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-38 | `test_alta_sin_un_dato_obligatorio[tipo_medicion]` | M09, M15, M102 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[ TOR001-False]` | M15, M35 | M35: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[-False]` | M09, M15, M36 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[7791234567890-True]` | M10, M15, M39, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-39 | `test_formato_del_codigo[TOR 001-False]` | M15, M35 | M35: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[TOR#01-False]` | M15, M35 | M35: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[TOR-001-False]` | M15, M35 | M35: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[TOR.01-False]` | M15, M35 | M35: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[TOR001-F-False]` | M15, M35 | M35: `Failed` DID NOT RAISE ValidationError |
| CP-39 | `test_formato_del_codigo[TOR001-True]` | M10, M15, M39, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-39 | `test_formato_del_codigo[a1-True]` | M10, M15, M39, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-40 | `test_codigo_repetido[CLV001F]` | M10, M15, M37, M39, M65, M72, M75 | M37: `Failed` DID NOT RAISE ValidationError |
| CP-40 | `test_codigo_repetido[CLV001]` | M10, M15, M37, M39, M65, M75 | M37: `Failed` DID NOT RAISE ValidationError |
| CP-41 | `test_largo_del_nombre` | M02, M10, M15, M39, M71, M75, M94 | M02: `Failed` DID NOT RAISE ValidationError |
| CP-42 | `test_tipo_de_medicion[-False]` | M09, M15, M102 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-42 | `test_tipo_de_medicion[Litros-False]` | M15, M38 | M38: `Failed` DID NOT RAISE ValidationError |
| CP-42 | `test_tipo_de_medicion[Peso-True]` | M10, M15, M39, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-42 | `test_tipo_de_medicion[Unidades-True]` | M10, M15, M39, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-43 | `test_contenido_del_paquete[Peso-contenido5-True]` | M10, M15, M39, M71, M75, M94, M95 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-43 | `test_contenido_del_paquete[Peso-contenido6-True]` | M10, M15, M39, M71, M75, M94, M95 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-43 | `test_contenido_del_paquete[Peso-contenido7-False]` | M08, M15 | M08: `Failed` DID NOT RAISE ValidationError |
| CP-43 | `test_contenido_del_paquete[Peso-contenido8-False]` | M15, M43, M100 | M43: `Failed` DID NOT RAISE ValidationError |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido0-True]` | M10, M15, M39, M71, M75, M94, M95 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido1-True]` | M10, M15, M39, M71, M75, M94, M95 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido2-False]` | M15, M39, M44, M94 | M39: `assert 'cant_paquete' in {'tipo_medicion'}`  |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido3-False]` | M15, M43, M100 | M43: `Failed` DID NOT RAISE ValidationError |
| CP-43 | `test_contenido_del_paquete[Unidades-contenido4-False]` | M15, M100 | M100: `Failed` DID NOT RAISE ValidationError |
| CP-44 | `test_cantidad_de_reposicion[-5-False]` | M15, M58 | M58: `Failed` DID NOT RAISE ValidationError |
| CP-44 | `test_cantidad_de_reposicion[0-False]` | M15, M45, M58 | M45: `Failed` DID NOT RAISE ValidationError |
| CP-44 | `test_cantidad_de_reposicion[1-True]` | M10, M15, M39, M58, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-44 | `test_cantidad_de_reposicion[2.5-False]` | M15, M46, M58 | M46: `Failed` DID NOT RAISE ValidationError |
| CP-44 | `test_cantidad_de_reposicion[50-True]` | M10, M15, M39, M71, M75, M94, M96 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-45 | `test_cantidad_en_stock[Peso-stock4-True]` | M10, M15, M39, M71, M75, M94, M97 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-45 | `test_cantidad_en_stock[Peso-stock5-False]` | M15, M48, M49 | M48: `Failed` DID NOT RAISE ValidationError |
| CP-45 | `test_cantidad_en_stock[Unidades-stock0-True]` | M10, M15, M39, M71, M75, M94, M97 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-45 | `test_cantidad_en_stock[Unidades-stock1-True]` | M10, M15, M39, M71, M75, M94, M97 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-45 | `test_cantidad_en_stock[Unidades-stock2-False]` | M15, M47 | M47: `Failed` DID NOT RAISE ValidationError |
| CP-45 | `test_cantidad_en_stock[Unidades-stock3-False]` | M15, M48, M49 | M48: `Failed` DID NOT RAISE ValidationError |
| CP-46 | `test_precio_de_compra[precio0-True]` | M10, M15, M39, M71, M75, M94, M98 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-46 | `test_precio_de_compra[precio1-True]` | M10, M15, M39, M71, M75, M94, M98 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-46 | `test_precio_de_compra[precio2-True]` | M03, M10, M15, M39, M52, M71, M75, M94, M101 | M03: `django.db.utils.DataError` desbordamiento de campo numeric |
| CP-46 | `test_precio_de_compra[precio3-False]` | M15, M50 | M50: `Failed` DID NOT RAISE ValidationError |
| CP-46 | `test_precio_de_compra[precio4-False]` | M15, M101 | M101: `Failed` DID NOT RAISE ValidationError |
| CP-46 | `test_precio_de_compra[precio5-False]` | M07, M15 | M07: `Failed` DID NOT RAISE ValidationError |
| CP-47 | `test_umbral_minimo[-1-False]` | M15, M51 | M51: `Failed` DID NOT RAISE ValidationError |
| CP-47 | `test_umbral_minimo[0-True]` | M10, M15, M39, M71, M75, M94, M99 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-47 | `test_umbral_minimo[2.5-False]` | M15, M46 | M46: `Failed` DID NOT RAISE ValidationError |
| CP-47 | `test_umbral_minimo[30-True]` | M10, M15, M39, M71, M75, M94, M99 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock0-10-Stock ideal]` | M10, M15, M39, M40, M60, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock1-10-Stock bajo]` | M10, M15, M39, M40, M60, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-48 | `test_alta_registra_el_estado_de_stock[stock2-10-Sin stock]` | M10, M15, M39, M40, M59, M71, M75, M94, M97 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-50 | `test_paquete_fraccionable_crea_su_fraccionado` | M10, M15, M39, M65, M72, M75 | M72: `apps.inventario.models.ProductoEmpaquetado.producto_fraccionado.RelatedObjectDoesNotExist` ProductoEmpaquetado has no producto_fraccionado.. Did you mean: 'productofraccionado'? |
| CP-51 | `test_nombre_y_codigo_del_fraccionado` | M10, M15, M39, M63, M65, M72, M75 | M63: `AssertionError` assert 'Caja de clav...adas a granel' == 'Caja de clav...as - a granel' |
| CP-52 | `test_hereda_los_datos_del_paquete` | M10, M15, M39, M65, M72, M75 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-53 | `test_estado_inicial_del_fraccionado` | M04, M10, M15, M39, M40, M41, M42, M64, M65, M67, M72, M75 | M04: `assert True is False`  |
| CP-54 | `test_precio_del_fraccionado` | M10, M15, M18, M19, M22, M39, M62, M65, M72, M75, M95, M97 | M18: `AssertionError` assert Decimal('22.50') == Decimal('22.40') |
| CP-55 | `test_paquete_no_fraccionable_no_crea_fraccionado` | M10, M15, M39, M71, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-56 | `test_fraccionable_sin_codigo_del_fraccionado` | M09, M10, M15, M36, M39, M69, M70, M72, M94 | M09: `Failed` DID NOT RAISE ValidationError |
| CP-57 | `test_codigo_del_fraccionado_repetido` | M10, M15, M37, M39, M69, M70, M71, M72, M75, M94 | M37: `Failed` DID NOT RAISE ValidationError |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV 001F]` | M10, M15, M35, M39, M69, M72, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV#1]` | M10, M15, M35, M39, M69, M72, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV-001F]` | M10, M15, M35, M39, M69, M72, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-59 | `test_nombre_compuesto_de_cien_caracteres` | M10, M15, M39, M63, M65, M72, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-60 | `test_la_base_rechaza_dos_fraccionados_del_mismo_paquete` | M10, M15, M39, M65, M72, M75, M95, M97 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-81 | `test_baja_del_paquete_y_su_fraccionado` | M04, M10, M15, M39, M65, M72, M75, M76, M77, M91 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-82 | `test_baja_de_un_paquete_sin_fraccionado` | M04, M10, M15, M39, M71, M75, M77, M91, M94 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-83 | `test_el_fraccionado_no_se_da_de_baja_por_separado` | M04, M10, M15, M39, M65, M72, M75, M89 | M04: `assert True is False`  |
| CP-84 | `test_guardar_un_dato_invalido` | M10, M15, M39, M48, M49, M71, M75, M94 | M48: `Failed` DID NOT RAISE ValidationError |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_paquete-valor2]` | M10, M15, M39, M43, M71, M75, M94, M100 | M43: `Failed` DID NOT RAISE IntegrityError |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_reposicion-0]` | M10, M15, M39, M45, M71, M75, M94 | M45: `Failed` DID NOT RAISE IntegrityError |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[cant_stock-valor0]` | M10, M15, M39, M47, M71, M75, M94 | M47: `Failed` DID NOT RAISE IntegrityError |
| CP-85 | `test_la_base_rechaza_valores_fuera_de_rango[precio_compra-valor1]` | M10, M15, M39, M50, M71, M75, M94 | M50: `Failed` DID NOT RAISE IntegrityError |
| CP-86 | `test_la_base_rechaza_codigos_repetidos` | M10, M15, M37, M39, M65, M71, M75, M94 | M37: `Failed` DID NOT RAISE IntegrityError |
| CP-87 | `test_la_base_rechaza_un_producto_sin_tamano` | M09, M10, M15, M39, M71, M75, M94 | M09: `Failed` DID NOT RAISE IntegrityError |
| CP-88 | `test_baja_rechazada_por_pedido_pendiente` | M04, M10, M15, M39, M71, M75, M78, M86, M94 | M04: `AssertionError` Expected 'producto_en_pedido_pendiente' to be called once. Called 0 times. |
| CP-89 | `test_baja_rechazada_por_consulta_pendiente` | M04, M10, M15, M39, M71, M75, M79, M86, M94 | M04: `AssertionError` Expected 'producto_en_consulta_pendiente' to be called once. Called 0 times. |
| CP-90 | `test_baja_rechazada_por_reserva_pendiente_del_paquete` | M04, M10, M15, M39, M71, M75, M80, M86, M94 | M04: `AssertionError` producto_en_reserva_pendiente(<ProductoEmpaquetado: TOR001 — Caja de tornillos 6x40>) call not found |
| CP-91 | `test_baja_rechazada_por_reserva_pendiente_del_fraccionado` | M04, M10, M15, M39, M65, M72, M75, M81, M86 | M04: `AssertionError` producto_en_reserva_pendiente(<ProductoFraccionado: CLV001F — Caja de clavos 2 pulgadas - a granel>) call not found |
| CP-92 | `test_baja_correcta_consulta_y_avisa_a_descuentos` | M04, M10, M15, M39, M65, M72, M75, M76, M77, M78, M79, M80, M81, M82, M83, M84, M85, M91 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[consultas]` | M04, M10, M15, M39, M65, M72, M75, M79, M86 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[descuentos]` | M04, M10, M15, M39, M65, M72, M75, M86, M87, M91 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[pedidos]` | M04, M10, M15, M39, M65, M72, M75, M78, M86 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-93 | `test_falla_de_un_modulo_durante_la_baja[reservas]` | M04, M10, M15, M39, M65, M72, M75, M86 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-94 | `test_baja_de_un_producto_ya_dado_de_baja` | M04, M10, M15, M39, M71, M75, M77, M88, M91, M94 | M04: `django.core.exceptions.ValidationError` ['El producto ya está dado de baja.'] |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Categoria]` | M14, M15, M25, M28 | M14: `django.core.exceptions.ValidationError` ['La categoría ya está dada de baja.'] |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Marca]` | M14, M25, M28 | M14: `django.core.exceptions.ValidationError` ['La marca ya está dada de baja.'] |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Modelo]` | M14, M25, M28 | M14: `django.core.exceptions.ValidationError` ['El modelo ya está dado de baja.'] |
| CP-95 | `test_baja_de_una_clasificacion_ya_dada_de_baja[Tamano]` | M14, M25, M28 | M14: `django.core.exceptions.ValidationError` ['El tamaño ya está dado de baja.'] |
| CP-100 | `test_alta_de_un_producto_expirable_solicita_su_descuento[None]` | M10, M15, M39, M65, M72, M73, M74, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-100 | `test_alta_de_un_producto_expirable_solicita_su_descuento[descuento creado]` | M10, M15, M39, M65, M72, M73, M74, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-101 | `test_alta_de_un_producto_no_expirable` | M10, M15, M39, M65, M75, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-102 | `test_falla_del_modulo_de_descuentos_en_el_alta` | M10, M15, M39, M65, M70, M94 | M10: `AttributeError` 'RelatedManager' object has no attribute 'sincronizar_con_paquete' |
| CP-113 | `test_codigo_de_fraccionado_en_un_paquete_no_fraccionable` | M15, M68 | M68: `Failed` DID NOT RAISE ValidationError |

---

## 5. Hallazgos

### 5.1 Todos los casos fallan por la razón correcta

Los **155 casos** que pasaban fallaron con al menos una mutación de **su propia regla**, y el error es el que corresponde a lo que verifican. Algunos ejemplos:

| Caso | Mutación | Error obtenido |
|---|---|---|
| CP-113 | M68: se quita el control de D-57 | `DID NOT RAISE ValidationError` (el alta ya no se rechaza) |
| CP-56 a CP-58 | M69: el error del código del fraccionado queda en `cod_producto` | `assert 'cod_fraccionable' in {'cod_producto'}` |
| CP-44, CP-47 (2,5) | M46: `save()` no controla los decimales (D-60) | `DID NOT RAISE ValidationError` |
| CP-46 (99.999.999,99) | M52: precio de venta máximo menor | Error en `precio_compra` por el precio de venta máximo |
| CP-19 | M24: la base distingue mayúsculas | `DID NOT RAISE IntegrityError` |
| CP-88 a CP-91, CP-93 | M86: se modifica antes de consultar a los otros módulos | `assert True is False` (el producto quedó dado de baja) |
| CP-53 | M64: el fraccionado arranca con stock 1 | `assert Decimal('1.00') == Decimal('0')` |

### 5.2 Problemas encontrados

No se corrigieron durante la verificación. Las decisiones del autor están en la sección 7.

**Hallazgo 1. CP-52 no detecta que el fraccionado deje de heredar "es expirable" (M66).**
- **Qué pasó:** se quitó `es_expirable` de los datos que el fraccionado hereda del paquete y ninguna prueba falló.
- **Por qué:** CP-52 compara ese dato entre el paquete y el fraccionado, pero usa un paquete **no expirable** (`es_expirable = False`). Como el fraccionado tiene `False` por defecto, la comparación da igual aunque no se herede.
- **Tampoco lo detecta CP-100:** crea un producto expirable, pero solo verifica las llamadas al módulo de descuentos, no los datos del fraccionado.
- **Consecuencia:** la regla "el fraccionado hereda si es expirable" (CU-04 paso 3, RF-02, CO-02) no estaba verificada por ninguna prueba.

**Hallazgo 2. Ningún caso verifica que se rechace dar de baja un fraccionado ya dado de baja (M90).**
- **Qué pasó:** se quitó ese control en `ProductoFraccionado.dar_baja()` y ninguna prueba falló.
- **Por qué:** CP-94 verifica D-49 solo para el empaquetado (TOR001, sin fraccionado). El control del fraccionado, implementado en IMPL-011, no tenía un caso que lo pruebe.

### 5.3 Mutaciones no detectadas que no son problemas de las pruebas

| Mutación | Por qué no se detecta | Situación |
|---|---|---|
| M61: stock igual al umbral pasa a ser "Stock bajo" (D-11) | Ningún caso que pasa hoy usa stock igual al umbral. Lo verifica CP-49 (casos 30/30 y 0/0), que todavía falla porque falta `calcular_estado_stock()`. | Se verificará en la próxima operación. |
| M92: con precio de compra 0 se aplica igual la fórmula (D-19) | Es una mutación **equivalente**: 0 × factor = 0, el resultado no cambia. D-19 busca no gastar recursos, y eso solo se vería simulando una pieza interna, cosa que D-46 descartó a propósito. | Sin acción. |
| M93: `save()` no convierte un precio de compra nulo en 0 (D-01) | `crear()` ya descarta los datos vacíos antes de guardar, así que ninguna prueba que pasa llega a esa línea de `save()`. Solo se usaría si alguien asigna `None` y guarda directamente. | **Observación:** hoy esa línea no está cubierta por ninguna prueba. Puede volver a ser necesaria con `modificar()` (CO-04, precio de compra opcional). Se revisará al planificar esa operación. |

### 5.4 Otras observaciones

- **M91 (sin redondeo a centavos, D-13)** se detectó, pero de forma indirecta: falló la validación de decimales del precio de venta al guardar. Las pruebas propias del redondeo (CP-08 y CP-09) todavía fallan porque falta `FormulaCalculo.aplicar()`.
- **El tipo de medición vacío (CP-42)** lo detectan M09 y M102 (obligatoriedad), no la lista de valores (M38). Es correcto: "vacío" es un dato faltante, no un valor fuera de la lista.
- **M94 (rechazo de TOR001)** hace fallar 59 casos, porque TOR001 es también el código de los datos de prueba. Para CP-39 el error es el correcto (`{'cod_producto': ['mutación']}`).

---

## 6. Conclusión

- **Las 155 pruebas que pasan fallan por la razón correcta** cuando se rompe la regla que verifican. Su verde no depende solo de que exista `crear()`.
- **Hay dos reglas implementadas que no estaban verificadas por ninguna prueba:**
  - la herencia de `es_expirable` en el fraccionado (Hallazgo 1);
  - el rechazo de la baja repetida del fraccionado (Hallazgo 2).

  En ambos casos el código cumplía la regla, pero las pruebas no lo habrían notado si se rompiera.
- **La línea de `save()` que convierte un precio nulo en 0 no la alcanza ninguna prueba hoy** (M93). Se revisará con `modificar()`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion/mutaciones.py` y `mutacion/mutaciones_extra.py` (catálogo), `mutacion/ejecutar.py` (ejecutor) y `mutacion/res_MNN.xml` (resultado de cada mutación).

---

## 7. Correcciones aprobadas por el autor y nueva verificación

### 7.1 Cambios en las pruebas

| CP | Cambio | Hallazgo |
|---|---|---|
| CP-52 | Se corre en dos casos: con el paquete fraccionable CLV001 (no expirable) y con el paquete fraccionable y **expirable** TOR001. Compara los datos heredados del fraccionado **registrado** (leído de la base). | 1 |
| CP-100 | Verifica además que el fraccionado quedó registrado como expirable. | 1 |
| CP-94 | Se corre en dos casos: con TOR001 (sin fraccionado), que prueba la baja repetida del empaquetado, y con CLV001, que prueba además la baja repetida del fraccionado. | 2 |

**Problema encontrado durante la corrección.** La primera propuesta para CP-94 usaba solo CLV001. Al verificarla, la mutación M88 (se quita el rechazo de la baja repetida **del empaquetado**), que antes se detectaba, dejó de detectarse. El motivo: al volver a dar de baja CLV001, el rechazo lo producía su fraccionado, que ya estaba dado de baja, y no el empaquetado. La prueba pasaba por una razón equivocada. Se informó al autor, que eligió correr CP-94 con los dos paquetes. Así cada regla se prueba en una situación donde nada más puede producir el error.

### 7.2 Verificación después de los cambios

- **Proyecto:** pasan **157** casos. Son los 155 de antes, más el caso expirable de CP-52 y el caso con fraccionado de CP-94. Los otros 99 fallos (operaciones todavía no implementadas) y las 7 pruebas omitidas no cambiaron.
- **Copia:** se repitieron, con las pruebas nuevas, las mutaciones de los hallazgos y las que afectaban a los casos modificados.

| Mutación | Regla | Casos que la detectan ahora | Error |
|---|---|---|---|
| M66 | El fraccionado no hereda si es expirable | CP-52 (caso expirable), CP-100 (los dos casos) | `AssertionError: es_expirable` / `assert False is True` |
| M90 | Dar de baja un fraccionado ya dado de baja no se rechaza | CP-94 (caso CLV001) | `DID NOT RAISE ValidationError` |
| M88 | Dar de baja un paquete ya dado de baja no se rechaza | CP-94 (caso TOR001) | `DID NOT RAISE ValidationError` |
| M65 | El fraccionado no hereda la marca | CP-52 (los dos casos), entre otros | Error en `marca` |
| M76 | La baja del paquete no da de baja al fraccionado | CP-94 (caso CLV001), entre otros | `DID NOT RAISE ValidationError` |
| M77 | La baja del paquete no lo marca como dado de baja | CP-94 (los dos casos), entre otros | `DID NOT RAISE ValidationError` / rechazo del fraccionado |

**Resultado:** los dos hallazgos quedan cubiertos, y ningún caso modificado perdió la capacidad de detectar lo que ya detectaba.
