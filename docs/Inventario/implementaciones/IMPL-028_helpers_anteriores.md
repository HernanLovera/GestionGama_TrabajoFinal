# IMPL-028: decisión sobre los helpers anteriores a las pruebas

| | |
|---|---|
| **Fecha** | 15/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Decisión (D-78) y eliminación de un método sin uso |
| **Aprobado por** | Autor del proyecto (15/10/2026) |
| **Decisiones** | D-78 (nueva) |

---

## 1. Motivo

Desde IMPL-002 quedaba pendiente decidir qué hacer con los helpers de `apps/inventario/models.py` que existían antes de reescribir las pruebas y que no figuran con ese nombre en la documentación. Con el modelo de inventario completo (IMPL-027), se revisó dónde se usa cada uno.

## 2. Decisión (D-78)

| Grupo | Helpers | Decisión |
|---|---|---|
| Los usan las operaciones del modelo para cumplir reglas documentadas (probados a través de ellas) | `validar_codigo` (D-21), `CENTAVOS` y `CIEN` (RF-06, D-13, D-68), `CERO` (D-01, D-19), `factor` (RF-06), `PROFUNDIDAD_MAXIMA` y `nivel` (CU-07), `admite_stock_decimal()` (D-20), `asignar_tipo_producto()` (D-08), `propagar_al_fraccionado()` (CU-02, RF-02), `CAMPOS_HEREDADOS` y `SUFIJO_NOMBRE` (CU-04, RF-02), `dividir_por_contenido()` (D-29, D-68) | **Se mantienen.** |
| Solo sirven para mostrar datos (los usan las vistas y plantillas viejas) | `formatear_decimal()`, `cant_stock_texto`, `cant_paquete_texto`, `expresion`, `es_fraccionado`, `obtener_inst_hija` | **Se deciden al adaptar las vistas.** |
| Sin uso en el modelo | `ProductoFraccionado.calcular_precio_compra()` (solo lo usaba la vista vieja de ventas, app desactivada) | **Se quitó.** Si el módulo de ventas necesita el costo de la unidad suelta, se agregará con sus pruebas. |

`es_entero()` ya estaba decidido (D-60).

## 3. Qué se hizo

- `apps/inventario/models.py`: se eliminó `ProductoFraccionado.calcular_precio_compra()`.
- `apps/ventas/views.py` lo usaba solo si existía (`hasattr`), así que no se rompe. La app de ventas está desactivada y se adaptará en su momento.
- Documento de pruebas: decisión D-78 en §3.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Suite completa | **290 pasan**, 0 fallan, 12 omitidas (sin cambios). |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

## 5. Próximo paso

A definir por el autor. Pendientes:
- adaptar formularios, vistas, plantillas, admin y comandos de inventario (y decidir ahí los helpers de pantalla);
- las correcciones de la documentación del TF (§8).
