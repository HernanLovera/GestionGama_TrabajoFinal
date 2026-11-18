# IMPL-012: corrección de casos del alta y nuevos CP-113 y CP-114

| | |
|---|---|
| **Fecha** | 11/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (TDD): corrección de casos existentes y casos nuevos, antes de implementar `crear()` |
| **Aprobado por** | Autor del proyecto (11/10/2026) |
| **Decisiones nuevas** | D-57, D-58, D-59 (se registraron también D-55 y D-56, ya tomadas antes) |
| **Pruebas** | Corregidos: CP-01, CP-38 a CP-47, CP-56 a CP-58. Nuevos: CP-113, CP-114 |
| **Documentación** | CU-01, CU-04, CU-20, RF-01, RF-06, DSD CO-02, MR (`Producto.precio_venta`) |

**No se modificó código de la aplicación.** Solo cambiaron el documento de pruebas y `test_models.py`.

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Valores guardados de las opciones | Se guardarán los textos de la documentación ("Unidades", "Peso", "Empaquetado", "Fraccionado", "Sin stock", "Stock bajo", "Stock ideal"). Se aplica al implementar `crear()`. |
| Clave del error del código del fraccionado | `cod_fraccionable`. |
| Código de fraccionado en un producto no fraccionable | Se rechaza el alta con error en `cod_fraccionable`, como control de seguridad aunque la pantalla bloquee ese dato (**D-57**). Caso nuevo **CP-113**. |
| `calcular_estado_stock()` | Va como una operación aparte. `crear()` usa el cálculo que ya existe. |
| Nombre del fraccionado de más de 100 caracteres | La pantalla limitará el nombre de **todo** producto a 89 caracteres (**D-58**; resuelve D-18). |
| Orden de los errores del alta | Se deja como está: primero se valida el paquete y después el fraccionado. |
| Precio de compra máximo | Con el máximo del MR (99.999.999,99) y la fórmula por defecto, el precio de venta no entraba en `number(10,2)`. `precio_venta` pasa a `number(12,2)` y, si aun así se supera el máximo, el alta se rechaza con error en `precio_compra` (**D-59**). Caso nuevo **CP-114**. |
| Numeración de los casos nuevos | Van al final (CP-113, CP-114). El documento muestra los casos en orden numérico (6.1) y una tabla que asigna cada CP a su sección (6.2). En el código, cada prueba va dentro de la clase de su sección. |
| Precondiciones | Describen solo el estado del sistema antes de la prueba. Los datos de entrada van en el paso 1. "No hay productos registrados" va donde el resultado esperado comprueba que no se registró nada. |
| `forms.py` y `poblar_inventario.py` | Se actualizarán más adelante, cuando se adapten formularios y comandos. |

---

## 2. Qué se hizo

### 2.1 Documento de pruebas ([PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md))

**Nueva estructura de la sección 6:**
- **6.1 Casos de prueba (en orden numérico):** CP-01 a CP-114, sin subtítulos de sección.
- **6.2 Clasificación de los casos por sección:** una fila por sección con sus CP. Por ejemplo, "5. Alta de producto empaquetado: CP-33 a CP-48, CP-114" y "7. Alta del producto fraccionado: CP-50 a CP-60, CP-113".

**Casos corregidos:**

| CP | Cambio |
|---|---|
| CP-01 | Resultado esperado: `precio_venta` decimal(12,2). Referencia a D-59. |
| CP-38, CP-39, CP-41 a CP-45, CP-47, CP-56, CP-58 | Se quitó la fórmula de la precondición (no se verifica el precio) y se agregó "No hay productos registrados". El paso 1 prepara los datos válidos del empaquetado y los siguientes cambian solo el dato que se prueba. |
| CP-40, CP-57 | La precondición indica cuál es el único producto registrado; los datos de entrada pasan al paso 1. |
| CP-46 | Mantiene la fórmula (determina si el precio de venta del máximo entra). Referencia a D-59; el resultado esperado aclara que 99.999.999,99 da un precio de venta de 223.999.999,98, dentro de number(12,2). |

**Casos nuevos:**

| CP | Sección | Qué verifica |
|---|---|---|
| CP-113 | 7. Alta del producto fraccionado | Código de fraccionado en un paquete no fraccionable → error en el código del fraccionado y ningún producto registrado (D-57). |
| CP-114 | 5. Alta de producto empaquetado | Con la fórmula en factor 200 (IVA 21 %, ganancia 19.879 %): 49.999.999,99 se registra con precio de venta 9.999.999.998,00; 50.000.000,00 se rechaza con error en el precio de compra y ningún producto registrado (D-59). |

**Otras secciones:**
- **§3:** se agregaron D-55 a D-59, y D-18 indica que queda resuelta por D-58. D-55 y D-56 ya se habían tomado antes, pero no figuraban en el documento.
- **§7, matriz de cobertura:** se regenera sola e incluye CP-113 y CP-114.
- **§8, cambios a la documentación del TF:**
  - **MR:** `precio_venta` pasa a `number(12,2)`.
  - **Modelo de dominio:** "bajo stock" debe decir "stock bajo".
  - **RF-01 y CU-01:** el rechazo del código de fraccionado en un producto no fraccionable, el límite de 89 caracteres y el rechazo por precio de venta fuera de rango.

### 2.2 Código de pruebas (`apps/inventario/tests/test_models.py`)

| Cambio | Ubicación |
|---|---|
| CP-01: `precio_venta` con `max_digits=12` | `TestEstructura.test_atributos_de_producto` |
| CP-114: `test_precio_de_venta_fuera_de_rango` (2 casos) | `TestAltaProductoEmpaquetado`, después de CP-48 |
| CP-113: `test_codigo_de_fraccionado_en_un_paquete_no_fraccionable` | `TestAltaProductoFraccionado`, después de CP-60 |

Los casos corregidos solo en el documento no cambiaron su código, porque ya usaban esos mismos datos (fixture `datos_paquete`).

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| fase roja 5 ([Pruebas_FRoja_Inventario_5](../pruebas/Pruebas_FRoja_Inventario_5.md)) | 261 casos: 46 pasan, 116 fallan, 92 con error de preparación, 7 omitidos. |
| CP-01 | Falla, como se esperaba (`Producto.precio_venta.max_digits`): el modelo todavía tiene decimal(10,2). |
| CP-113 | Falla, como se esperaba: falta `ProductoEmpaquetado.crear()`. |
| CP-114 | Falla, como se esperaba: falta `FormulaCalculo.modificar()` (lo usa para dejar la fórmula en factor 200). Pasará cuando existan `crear()` y `modificar()`. |
| Resto de la suite | Sin cambios respecto de la fase verde 2. |
| `ruff check` del archivo de pruebas | Dos avisos de línea larga (E501) en líneas 927 y 994 (CP-63 y CP-69), que ya existían antes de este cambio. No se tocaron. |

---

## 4. Problemas encontrados

- **Contradicción en la documentación sobre el precio máximo:** el precio de compra máximo del MR, multiplicado por la fórmula por defecto, no entraba en `precio_venta number(10,2)`. CP-46 habría fallado en la fase verde aunque `crear()` estuviera bien. El autor lo resolvió con D-59.
- **Precondiciones mal planteadas:** varios casos incluían la fórmula sin usarla, y los datos de entrada no estaban descriptos. Se corrigieron según lo indicado por el autor.

---

## 5. Pendientes

- Las dos llamadas a `crear_desde_paquete` en `forms.py` y `poblar_inventario.py` se actualizarán al adaptar esos archivos.
- La plantilla `_tabla_productos.html` y `poblar_inventario` usan los valores viejos de las opciones ("sin_stock", "unidades", etc.). Se adaptarán en el futuro.
- El límite de 89 caracteres del nombre (D-58) se aplica en la pantalla.
- El precio de venta también puede superar el máximo al modificar el precio de compra (CU-02) o la fórmula (CU-24, recálculo). Sus casos se plantearán al planificar esas operaciones.

---

## 6. Próximo paso

Implementar `ProductoEmpaquetado.crear()` y `ProductoFraccionado.crear()` (IMPL-013), con la migración de los valores de las opciones y de `precio_venta` a decimal(12,2), previa aprobación del autor.
