# IMPL-013: `crear()` del producto empaquetado y del fraccionado

| | |
|---|---|
| **Fecha** | 11/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Implementación de una operación del dominio (método a, D-55) y migración |
| **Aprobado por** | Autor del proyecto (11/10/2026) |
| **Decisiones** | D-01, D-08, D-09, D-12, D-15, D-22, D-29, D-35, D-37, D-48, D-57, D-59, D-60 (nueva) |
| **Pruebas** | CP-01, CP-33 a CP-48, CP-50 a CP-60, CP-100 a CP-102, CP-113, CP-114 |
| **Documentación** | CU-01, CU-04, CU-20, CU-90, CO-02, DSD CO-02, RF-01, RF-02, RF-06, MR, DEP-07a |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Valores guardados de las opciones | Los textos de la documentación. La constante `BAJO_STOCK` pasa a llamarse `STOCK_BAJO`. |
| Precio de venta máximo | Control en `clean()` del empaquetado, con la constante `PRECIO_VENTA_MAXIMO` y el mensaje propuesto (D-59). |
| Decimales en campos enteros | Django convierte 2,5 en 2 sin avisar. Se descartaron un campo propio, el control en cada operación, cambiar el tipo de campo y no controlarlo en el modelo. Quedó así: control en el `save()` de cada modelo, **antes** de la validación de Django, con la función común `es_entero()`. Si hay un decimal, se informa primero ese error (**D-60**). El método no puede llamarse `clean_fields` porque ese nombre ya es un método de Django que se ejecuta en cada validación. |
| `es_entero()` | Queda aprobada como función común del modelo (deja de estar entre los helpers pendientes). Se amplió para aceptar `float`. |
| `calcular_estado_stock()` | Va como operación aparte. `crear()` usa el cálculo existente a través de `save()`. |
| `forms.py` y `poblar_inventario.py` | Sus llamadas a `crear_desde_paquete` se actualizarán más adelante. |

---

## 2. Qué se hizo

### 2.1 `apps/inventario/models.py`

| Cambio | Detalle |
|---|---|
| Import de DEP-07a | `solicitar_descuento_expiracion`, junto a `quitar_de_descuentos`. |
| `PRECIO_VENTA_MAXIMO` | `Decimal("9999999999.99")`, el máximo de number(12,2) (D-59). |
| `es_entero(valor)` | Acepta Decimal, float o int (`Decimal(str(valor))`). |
| Opciones de `Producto` | `TipoMedicion`: "Unidades", "Peso". `TipoProducto`: "Empaquetado", "Fraccionado". `EstadoStock`: "Sin stock", "Stock bajo" (constante `STOCK_BAJO`), "Stock ideal". |
| `Producto.precio_venta` | `max_digits=12`. |
| `ProductoEmpaquetado.save()` | Antes de `full_clean()`, rechaza decimales en `umbral_minimo` y `cant_reposicion` con error en el campo (D-60). |
| `ProductoEmpaquetado.crear(...)` | Nuevo. Firma por palabras clave. Pasos: rechaza `cod_fraccionable` si el producto no es fraccionable (D-57); en una transacción guarda el paquete (los opcionales vacíos toman su valor por defecto), crea el fraccionado si corresponde y, si es expirable, llama a DEP-07a por el paquete y por el fraccionado. |
| `ProductoEmpaquetado.clean()` | Agrega el rechazo si el precio de venta calculado supera el máximo, con error en `precio_compra` (D-59). |
| `ProductoFraccionado.crear(paquete, cod_producto)` | Nuevo; reemplaza a `crear_desde_paquete()`, que se eliminó. Arma el nombre "<paquete> - a granel" con stock 0 y guarda. Si falla la validación, el error del código pasa a la clave `cod_fraccionable` y se conservan los demás errores. |

**Diferencias con el ejemplo aprobado:**
- `crear()` quedó escrito **después** de `save()`, no antes. Lo exige la regla de estilo de Django que controla `ruff` (DJ012: `save()` va antes de los métodos propios).
- El control de enteros quedó en `save()` y no en `crear()`, como decidió el autor después del primer ejemplo.

### 2.2 Migración `0004_opciones_documentacion_y_precio_venta`

La generó Django con `makemigrations --skip-checks`. Cambia las opciones y el valor por defecto de `estado_stock`, las opciones de `tipo_medicion` y `tipo_producto`, y `precio_venta` a decimal(12,2). Se aplicó a la base de desarrollo, que tenía 0 productos, así que no hubo datos que convertir.

### 2.3 Documento de pruebas

- **§3:** se agregó D-60.
- **CP-44 y CP-47:** ahora la referencian, así que figura en la matriz de cobertura.

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `ruff check apps/inventario/models.py` | Sin observaciones. |
| `makemigrations --check` | Sin cambios pendientes. |
| fase verde 3 ([Pruebas_FVerde_Inventario_3](../pruebas/Pruebas_FVerde_Inventario_3.md)) | 261 casos: **155 pasan** (antes 46), 99 fallan, **0 con error de preparación** (antes 92), 7 omitidos. |
| Casos de esta operación | Pasan todos: CP-01, CP-33 a CP-35, CP-37 a CP-48, CP-50 a CP-60, CP-100 a CP-102 y CP-113. |
| Bajas de productos (IMPL-011) | Ahora sí se verifican y pasan: CP-21, CP-22 y CP-81 a CP-95. |
| CP-36 y CP-114 | Siguen fallando por falta de `FormulaCalculo.modificar()`, que usan en su preparación. |
| Resto de los fallos | Operaciones que todavía no existen. La excepción son CP-17, CP-28 y CP-30, que fallan por el campo `__all__` del nombre repetido (pendiente aparte). |

---

## 4. Problemas encontrados

| Problema | Solución |
|---|---|
| Django trunca 2,5 a 2 en los campos enteros sin dar error, así que CP-44 y CP-47 no podían cumplirse. | D-60: control en `save()` antes de la validación. |
| El precio de venta se calcula después de validar, así que un desborde llegaba a la base como error de base de datos y no como error de validación. | Control en `clean()` contra `PRECIO_VENTA_MAXIMO` (D-59). |
| `ruff` (DJ012) pidió que `save()` esté antes de los métodos propios. | `crear()` se movió después de `save()`. |

---

## 5. Pendientes

- `forms.py` (línea 488) y `poblar_inventario.py` (línea 327) siguen llamando a `crear_desde_paquete`, que ya no existe. Se adaptarán junto con el resto de esos archivos, que ya estaban rotos.
- La plantilla `_tabla_productos.html` y `poblar_inventario` usan los valores viejos de las opciones. Se adaptarán en el futuro.
- `FormulaCalculo.save()` tendrá el mismo control de enteros (D-60) para `iva` y `ganancia`, cuando se implemente `FormulaCalculo.modificar()` (CP-11).

---

## 6. Próximo paso

`calcular_estado_stock()` (CP-49, CP-80), con el método a.
