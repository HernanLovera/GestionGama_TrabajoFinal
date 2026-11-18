# IMPL-021: redondeo comercial del precio del fraccionado

| | |
|---|---|
| **Fecha** | 12/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (un caso nuevo) y corrección de una regla existente, con fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (12/10/2026) |
| **Decisiones** | D-29, D-68 |
| **Pruebas** | CP-119 (nuevo) |
| **Documentación** | CU-04 paso 5, CU-23 paso 5, RF-02 |

---

## 1. Motivo

En IMPL-020 se fijó el redondeo comercial para `aplicar()` (D-68). Se observó que el precio del fraccionado (precio de venta del paquete / contenido) seguía con el redondeo bancario por defecto. El autor decidió aplicarle también el redondeo comercial, para que todos los precios se redondeen igual.

---

## 2. Pruebas

**CP-119** (nuevo, sección 7): alta de TOR001 fraccionable, con 10 unidades por paquete y precio de compra 0,11. El precio de venta del paquete es 0,25 (0,2464). El del fraccionado tiene que ser 0,03 (exacto 0,025); con redondeo bancario sería 0,02.

El caso y el cambio se presentaron al autor y se aprobaron antes de integrarlos.

---

## 3. Implementación (`apps/inventario/models.py`)

`ProductoFraccionado.dividir_por_contenido()` redondea con `ROUND_HALF_UP`.

Este método lo usan dos cálculos:
- **`calcular_precio_venta()`**, el precio del fraccionado, que es el que verifica CP-119.
- **`calcular_precio_compra()`**, el costo de una unidad suelta. Es uno de los helpers sin respaldo en la documentación, pendientes de decidir. También queda con redondeo comercial.

No hizo falta una operación vacía: el cálculo ya existía, y la prueba nueva falló con el código anterior por su regla.

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_12](../pruebas/Pruebas_FRoja_Inventario_12.md)) | CP-119 falló por su regla: `assert Decimal('0.02') == Decimal('0.03')`. Pasan 230 casos. |
| Fase verde 10 ([Pruebas_FVerde_Inventario_10](../pruebas/Pruebas_FVerde_Inventario_10.md)) | **231 pasan**, 40 fallan, 7 omitidas. |
| Comparación caso por caso con la fase roja 12 | Solo cambió CP-119. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

---

## 5. Problemas encontrados

Ninguno.

---

## 6. Próximo paso

Siguiente operación del método a, a definir por el autor. Quedan: `unidades_al_fraccionar()`, `descontar_stock()`, `aumentar_stock()` y el campo del error de nombre repetido.
