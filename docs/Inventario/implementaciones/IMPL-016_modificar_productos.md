# IMPL-016: `modificar()` del producto empaquetado y del fraccionado

| | |
|---|---|
| **Fecha** | 11/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (casos corregidos y nuevos) e implementación de una operación del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (11/10/2026) |
| **Decisiones** | D-01, D-19, D-37, D-47, D-48, D-59, D-61 (nueva), D-62 (nueva), D-63 (nueva) |
| **Pruebas** | CP-61 a CP-67, CP-76 a CP-78; corregido CP-65; ampliados CP-67 y CP-77; nuevo CP-115 |
| **Documentación** | CU-02, CU-05, CO-04, CO-08, DSD CO-04, DSD CO-08, RF-01, RF-02, RF-06 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Datos vacíos al modificar | Todos los datos modificables son obligatorios: ninguno puede quedar vacío (**D-61**). La documentación es ambigua: CO-04 y CO-08 no exigen el stock y CO-04 tampoco el precio. Se agregó a §8 del documento de pruebas. |
| Precio de compra 0 al modificar | Se acepta (≥ 0); solo se rechaza el campo vacío (**D-62**). CU-02 dice "mayor a cero" y debe decir "mayor o igual a cero" (agregado a §8). |
| Conversión de un precio vacío en 0 en `save()` | Se mantiene como medida de seguridad por si un vacío llegara a `save()` (**D-63**), aunque `crear()` y `modificar()` no la necesiten. |
| Control del precio vacío en `modificar()` | Hace falta porque `save()` convertiría el vacío en 0 antes de validar (D-63). Se controla al principio de `modificar()`, con error en `precio_compra`. |
| Error de validación | Si la modificación se rechaza, el objeto se recarga desde la base para que no queden en memoria datos que no se guardaron. |
| Precio de venta fuera de rango al modificar | Caso nuevo **CP-115**. |
| Estilo | En `ProductoEmpaquetado.modificar()`, una sola asignación para todos los atributos, con saltos de línea. |
| Método de trabajo | Operación vacía primero, igual que en IMPL-015. Los casos de prueba se presentaron al autor antes de integrarlos. |

---

## 2. Pruebas

| CP | Cambio |
|---|---|
| CP-65 | **Reescrito:** "Precio de compra vacío o en 0 al modificar". El vacío se rechaza y el paquete y el fraccionado conservan sus precios; el 0 se acepta y deja precio de venta 0 en los dos. |
| CP-67 | **Ampliado:** seis casos más de datos vacíos (nombre, modelo, categoría, tamaño, reposición y stock). Verifica que no cambien ni el objeto ni el registro de la base. |
| CP-77 | **Ampliado:** caso sin stock. Verifica que no cambien ni el objeto ni el registro. |
| CP-115 | **Nuevo** (sección 8): con la fórmula en factor 200, 49.999.999,99 se acepta y 50.000.000,00 se rechaza con error en el precio de compra. |

En el documento de pruebas se registraron los casos, las decisiones D-61 a D-63 y, en §8, los cambios a CU-02, CU-05, CO-04 y CO-08.

---

## 3. Implementación (`apps/inventario/models.py`)

| Método | Detalle |
|---|---|
| `ProductoEmpaquetado.modificar(*, nombre, marca, modelo, categoria, tamano, precio_compra, cant_reposicion, cant_stock)` | 1. Rechaza un precio vacío. 2. Asigna los ocho datos en una sola asignación. 3. Guarda dentro de una transacción; `save()` valida (incluidos D-59 y D-60), recalcula el precio y el estado, y propaga al fraccionado. 4. Si la validación falla, recarga el objeto desde la base y vuelve a lanzar el error. |
| `ProductoFraccionado.modificar(nombre, cant_stock)` | Asigna los dos datos y guarda. Si la validación falla, recarga el objeto y vuelve a lanzar el error. |

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_7](../pruebas/Pruebas_FRoja_Inventario_7.md)), con `modificar()` vacío | CP-61 a CP-67 y CP-76 a CP-78 fallaron por su regla (`assert Decimal('2240.00') == Decimal('4480.00')`, `DID NOT RAISE ValidationError`, etc.). 272 casos: 168 pasan. |
| Fase verde 5 ([Pruebas_FVerde_Inventario_5](../pruebas/Pruebas_FVerde_Inventario_5.md)), con la implementación | **197 pasan** (antes 168), 68 fallan, 7 omitidas. |
| CP-115 | Falla porque falta `FormulaCalculo.modificar()`. |
| CP-98 | Falla porque falta importar DEP-05 (`descontar_stock()`). |
| `ruff check` | Sin observaciones en `models.py`. En `test_models.py` siguen solo los dos avisos de línea larga que ya existían. |

---

## 5. Problemas encontrados

- **CP-65 contradecía la decisión nueva:** esperaba que el precio vacío se guardara en 0. Se reescribió con aprobación del autor.
- **El precio vacío no lo detecta la validación de Django,** porque `save()` lo convierte en 0 antes (D-63). Se resolvió con el control explícito en `modificar()`.

---

## 6. Próximo paso

Siguiente operación del método a, a definir por el autor. Quedan pendientes: `modificar_umbral()`, `unidades_al_fraccionar()`, `descontar_stock()`, `aumentar_stock()`, `sincronizar_con_origen()`, las operaciones de `FormulaCalculo` y el campo del error de nombre repetido.
