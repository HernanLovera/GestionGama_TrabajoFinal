# IMPL-004 — Reescritura de las pruebas de modelos de Inventario bajo TDD

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (fase "roja" de TDD; sin cambios en el código de la aplicación) |
| **Aprobado por** | Autor del proyecto (09/10/2026) |
| **Documento de pruebas** | [`docs/pruebas/PRUEBAS_inventario_modelos.md`](../pruebas/PRUEBAS_inventario_modelos.md) (CP-01 a CP-87) |
| **Reemplaza** | Las pruebas de [IMPL-001](IMPL-001_pruebas_modelos_inventario.md) |

---

## 1. Motivo

El autor observó que las pruebas de IMPL-001 no cumplían TDD:

1. Parte de ellas provenía del código existente y no de la documentación (formatos de texto, métodos auxiliares, conteos internos).
2. Se había construido un prototipo del modelo para "validar" las pruebas antes de su aprobación.
3. Los nombres de los métodos salían del código viejo o eran inventados, en lugar de basarse en los DSD.

Además, el autor incorporó una plantilla obligatoria para documentar los casos de prueba (`docs/Estructuracaso de prueba.docx`).

---

## 2. Qué se hizo

### 2.1 Trabajo previo con el autor

- Lectura de los DSD de inventario (CO-01 a CO-31 y CO-44 a CO-46) para identificar las operaciones de cada clase del dominio.
- Decisiones del autor D-27 a D-37: nombres en *snake_case* descriptivos y breves, lista de métodos aprobada, resolución de contradicciones de los DSD, alcance (controles que dependen de otros módulos quedan fuera) y formato de los errores.

### 2.2 Archivos reemplazados

| Archivo | Contenido |
|---|---|
| `apps/inventario/tests/test_models.py` | 87 pruebas (CP-01 a CP-87), escritas solo a partir de la documentación y de las decisiones del autor. |
| `apps/inventario/tests/conftest.py` | Datos de prueba creados con las operaciones del dominio (`crear()`), con los nombres de clase del MR. |
| `docs/pruebas/PRUEBAS_inventario_modelos.md` | Documento de pruebas con la plantilla del autor (una tabla por caso), decisiones D-01 a D-37, operaciones del dominio, matriz de cobertura y cambios a realizar en la documentación del TF. |

### 2.3 Diferencias con las pruebas anteriores

- Se eliminaron las pruebas sin respaldo en la documentación (grupo A): formato de la expresión de la fórmula, conteos del recálculo, `es_fraccionado`, `obtener_inst_hija`, textos de presentación, `formatear_decimal`, `calcular_precio_compra`, `dividir_por_contenido`, prueba de migraciones y prueba de "nombres anteriores".
- Las pruebas invocan las operaciones del dominio aprobadas (D-34) en lugar de efectos indirectos de `save()`.
- Clases, estados y tipos usan los nombres del MR y de los CU (`Categoria`, "Sin stock", "Unidades", "Empaquetado", etc.).
- Los cambios a la documentación del TF del documento anterior se conservaron. Se sumó la sección de DSD (CO-02, CO-06, CO-10 y CO-46).
- "Resultado obtenido" y "Estado de la prueba" quedan vacíos hasta implementar.

---

## 3. Estado de la suite al finalizar

`pytest apps/inventario/tests/test_models.py`: **la recolección falla** con `ImportError: cannot import name 'Categoria'`.

**Es el estado esperado en TDD.** Las pruebas describen el modelo acordado y el código actual todavía no lo cumple: usa otros nombres de clase (`CategoriaProducto`, etc.) y otros valores de estado, y no tiene las operaciones del dominio. Este resultado no se registra en el documento de pruebas: "Resultado obtenido" se completa recién al ejecutar sobre la implementación.

---

## 4. Problemas encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | Pruebas anteriores basadas en código existente y verificadas contra un prototipo. | Reescritas desde la documentación; sin prototipo ni ejecución previa a la aprobación. |
| 2 | Los DSD definen métodos y algunas versiones se contradicen con los CU/RF (precio del fraccionado con el precio de compra, baja del empaquetado omitida, alta de categoría sin padre). | Resueltas por el autor (D-29, D-30, D-33) y registradas como cambios a la documentación (§8.6 del documento de pruebas). |
| 3 | Markdown no permite celdas combinadas como las de la plantilla. | Los casos se escriben como tablas HTML dentro del `.md`, que VS Code y GitHub muestran correctamente. |
| 4 | Faltaba una fila de los cambios a la documentación del documento anterior (aclaración opcional de PK/FK). | Restituida antes de aplicar, a pedido del autor. |

---

## 5. Próximos pasos

1. Implementar el modelo de inventario para que cumpla CP-01 a CP-87, previa aprobación del autor. Incluye renombrar clases según el MR, adoptar los valores de estado y tipo de la documentación y agregar las operaciones del dominio. Requiere migración.
2. Ejecutar las pruebas y completar "Resultado obtenido" y "Estado de la prueba" en el documento.
3. Pendiente para la implementación: decidir sobre los elementos auxiliares (`validar_codigo`, `CERO`, `es_entero()`, `admite_stock_decimal()`, `nivel`, `PROFUNDIDAD_MAXIMA`).
