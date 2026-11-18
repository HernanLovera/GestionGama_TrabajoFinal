# IMPL-015: `calcular_estado_stock()`

| | |
|---|---|
| **Fecha** | 11/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Implementación de una operación del dominio. Primera con el ciclo completo: operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (11/10/2026) |
| **Decisiones** | D-03, D-11, D-12, D-28, D-34 |
| **Pruebas** | CP-49 (empaquetado, 7 casos), CP-80 (fraccionado, 4 casos) |
| **Documentación** | RF-03, CU-20, DSD CO-02 (`calcularEstado`) |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Lógica | Aprobada tal como se propuso. **Empaquetado:** "Sin stock" si la cantidad es 0 o menos; "Stock bajo" si es menor al umbral; si no, "Stock ideal" (igual al umbral es ideal, D-11). **Fraccionado:** "Sin stock" o "Stock ideal" (D-03, D-12). |
| Un método por clase | Cada clase tiene su propio `calcular_estado_stock()`, con el mismo nombre. Python usa el de la clase del objeto (polimorfismo, D-28). |
| Método de trabajo | La lógica ya existía con el nombre `calcular_estado()`, de antes de reescribir las pruebas. Para ver fallar las pruebas por su regla, el autor eligió crear primero la operación **vacía** y registrar la fase roja, y recién después implementarla. |

---

## 2. Qué se hizo

### Paso 1: operación vacía y fase roja

- Se agregó `calcular_estado_stock()` en las dos clases, devolviendo `None`. `save()` siguió usando `calcular_estado()`, así que nada más se vio afectado.
- **Fase roja** ([Pruebas_FRoja_Inventario_6](../pruebas/Pruebas_FRoja_Inventario_6.md)): los 11 casos de CP-49 y CP-80 fallaron con `AssertionError` (`assert None == 'Stock ideal'`, etc.). Es decir, por su regla, y no porque faltara el método. El resto quedó igual: pasan 157 casos.

### Paso 2: implementación

En `apps/inventario/models.py`:

| Cambio | Detalle |
|---|---|
| `ProductoEmpaquetado.calcular_estado_stock()` | Lógica aprobada, con tres estados según la cantidad y el umbral. |
| `ProductoFraccionado.calcular_estado_stock()` | Lógica aprobada, con dos estados. |
| `ProductoEmpaquetado.save()` y `ProductoFraccionado.save()` | Usan `calcular_estado_stock()`. |
| `calcular_estado()` | Eliminado de las dos clases. |

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `ruff check apps/inventario/models.py` | Sin observaciones. |
| Fase verde 4 ([Pruebas_FVerde_Inventario_4](../pruebas/Pruebas_FVerde_Inventario_4.md)) | **168 pasan** (antes 157), 88 fallan, 7 omitidas. |
| CP-49 y CP-80 | Pasan sus 11 casos. |
| Pruebas que dependen del estado guardado (CP-48, CP-53, etc.) | Siguen pasando. |

---

## 4. Problemas encontrados

Ninguno.

---

## 5. Pendientes

- `_tabla_productos.html` menciona `calcular_estado` en un comentario. Se actualizará al adaptar las plantillas.
- La mutación M61 de [Pruebas_Mutacion_Inventario_1](../pruebas/Pruebas_Mutacion_Inventario_1.md) (stock igual al umbral pasa a ser "Stock bajo") quedó pendiente de CP-49. Ahora se puede verificar si el autor lo pide. En la fase roja, CP-49 ya falló por su regla, incluido el caso 30/30.

---

## 6. Próximo paso

Siguiente operación del método a, a definir por el autor.
