# IMPL-019: `sincronizar_con_origen()`

| | |
|---|---|
| **Fecha** | 12/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (un caso ampliado) e implementación de una operación del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (12/10/2026) |
| **Decisiones** | D-29, D-34, D-67 (nueva) |
| **Pruebas** | CP-79 (ampliado) |
| **Documentación** | DSD CO-04 (`modificarProductoFraccionado`, `recalcularPrecioVenta`), RF-02 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Alcance de la sincronización | Toma del paquete los datos heredados **y** recalcula el precio de venta del fraccionado, como `modificarProductoFraccionado` y `recalcularPrecioVenta` en el DSD de CO-04 (**D-67**). No guarda. |
| Documentación del TF | En §8 se agregó que la guarda del DSD de CO-04 ("todos excepto precio_compra y cant_stock") debe decir que todos los datos modificables son obligatorios (D-61). |
| Método de trabajo | Casos de prueba y código presentados y aprobados antes de integrarlos; operación vacía primero. |

---

## 2. Pruebas

**CP-79:** además de los datos heredados, verifica que el precio de venta del fraccionado pase a 30,00 cuando el del paquete se cambia en memoria a 3000,00, y que en la base siga en 22,40 porque no se guarda nada. La precondición pasa a indicar la fórmula y los precios.

---

## 3. Implementación (`apps/inventario/models.py`)

| Cambio | Detalle |
|---|---|
| `ProductoFraccionado.sincronizar_con_origen()` | Copia los `CAMPOS_HEREDADOS` del paquete de origen y recalcula `precio_venta` con `calcular_precio_venta()` (precio de venta del paquete / contenido, D-29). |
| `ProductoFraccionado.save()` | Llama a `sincronizar_con_origen()` antes de validar. Ya no recalcula el precio aparte. |
| `ProductoFraccionado.clean()` | Llama a `sincronizar_con_origen()`. |
| `ProductoEmpaquetado.propagar_al_fraccionado()` | Llama a `sincronizar_con_origen()`. Ya no recalcula el precio aparte. Sigue guardando solo los campos heredados y el precio. |
| `sincronizar_con_paquete()` | Eliminado. |

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_10](../pruebas/Pruebas_FRoja_Inventario_10.md)), con la operación vacía | CP-79 falló por su regla (`assert <Marca Bahco> == <Marca: Fischer>`). Pasan 223 casos. |
| Fase verde 8 ([Pruebas_FVerde_Inventario_8](../pruebas/Pruebas_FVerde_Inventario_8.md)), con la implementación | **224 pasan**, 44 fallan, 7 omitidas. |
| Comparación caso por caso con la fase verde 7 | El único cambio es CP-79 (de falla a pasa). Mover el cálculo del precio a la sincronización no alteró ningún otro resultado. |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

---

## 5. Problemas encontrados

Ninguno.

---

## 6. Pendientes

- `apps/inventario/admin.py` (línea 171) menciona `sincronizar_con_paquete()` en un comentario. Se actualizará al adaptar el admin.

---

## 7. Próximo paso

Siguiente operación del método a, a definir por el autor. Quedan: `aplicar()`, `unidades_al_fraccionar()`, `descontar_stock()`, `aumentar_stock()` y el campo del error de nombre repetido.
