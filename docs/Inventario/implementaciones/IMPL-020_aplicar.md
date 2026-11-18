# IMPL-020: `FormulaCalculo.aplicar()`

| | |
|---|---|
| **Fecha** | 12/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (un caso nuevo) e implementación de una operación del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (12/10/2026) |
| **Decisiones** | D-13, D-19, D-34, D-68 (nueva) |
| **Pruebas** | CP-08, CP-09, CP-118 (nuevo) |
| **Documentación** | RF-06, CU-23 pasos 3 y 4 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Modo de redondeo | **Comercial: la mitad sube** (`ROUND_HALF_UP`, **D-68**). Hasta ahora se usaba, sin decisión documentada, el modo por defecto de Python (bancario: la mitad va al par, 0,025 → 0,02). Caso nuevo **CP-118**. En §8 se agregó aclararlo en RF-06 y CU-23. |
| Precio de compra vacío | `aplicar()` no lo contempla: no figura en la documentación y quien la llama ya descarta el precio 0 o vacío (D-19). |
| Método de trabajo | Casos y código presentados y aprobados antes de integrarlos; operación vacía primero. |

---

## 2. Pruebas

**CP-118** (nuevo, sección 2): con la fórmula en factor 1,25 (IVA 1 %, ganancia 24 %), 0,02 → 0,03 (exacto 0,025) y 0,06 → 0,08 (exacto 0,075). El primer caso distingue el redondeo comercial del bancario.

---

## 3. Implementación (`apps/inventario/models.py`)

| Cambio | Detalle |
|---|---|
| `FormulaCalculo.aplicar(precio_compra)` | `precio_compra × factor`, redondeado a centavos con `ROUND_HALF_UP`. |
| `ProductoEmpaquetado.calcular_precio_venta()` | Llama a `formula.aplicar()`. |
| `FormulaCalculo.calcular_precio_venta()` | Eliminado. |
| Import | `ROUND_HALF_UP` de `decimal`. |

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_11](../pruebas/Pruebas_FRoja_Inventario_11.md)), con la operación vacía | Los 6 casos de CP-08, CP-09 y CP-118 fallaron por su regla (`assert None == Decimal(...)`). Pasan 224 casos. |
| Fase verde 9 ([Pruebas_FVerde_Inventario_9](../pruebas/Pruebas_FVerde_Inventario_9.md)), con la implementación | **230 pasan**, 40 fallan, 7 omitidas. |
| Comparación caso por caso con la fase verde 8 | Solo cambiaron los 6 casos de esta operación. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

---

## 5. Problemas encontrados

Ninguno en la implementación.

**Observación para el autor:** el precio del fraccionado (`ProductoFraccionado.dividir_por_contenido()`, precio de venta del paquete / contenido) también se redondea a centavos, y sigue usando el redondeo bancario por defecto. D-68 habla de "los precios", así que podría corresponder aplicarle también el redondeo comercial, con un caso de prueba propio. Queda a decisión del autor.

---

## 6. Próximo paso

Siguiente operación del método a, a definir por el autor. Quedan: `unidades_al_fraccionar()`, `descontar_stock()`, `aumentar_stock()` y el campo del error de nombre repetido.
