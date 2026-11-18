# IMPL-060: consulta de descuento por plazo (paso 8)

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos (vistas, URL, tabla de plazos, ventana de la consulta y estilos) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/10/2026): decisiones, pruebas e implementación (con su cambio: el nombre de la vista) |
| **Decisiones** | D-211 a D-215 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-416 a CP-422 (9 casos) y un caso nuevo de CP-411 (3 casos en total) |
| **Documentación** | CU-96, su DSS, CO-109 y su DSD; CU-06; RNF-04, RNF-10; RF-20, RF-21; D-91, D-166, D-169, D-182, D-184, D-206 |

---

## 1. Qué se resolvió

El paso 8 del plan del módulo: la consulta de un descuento por plazo desde el botón "Ver (N)" de la columna "Productos" de la pantalla de descuentos. Es de solo lectura: muestra el descuento y sus productos con el precio antes y después de aplicarlo.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-211 a D-215):

- **La ventana (D-211):** nombre, porcentaje y plazo del descuento, y sus productos ordenados por nombre con su código, precio de venta y precio con el porcentaje del descuento (`precio_rebajado`, D-166).
- **Productos dados de baja (D-212):** siguen en la lista, con la fila entera tachada y la aclaración "dado de baja".
- **Cuenta de productos (D-213):** "Ver (N)" cuenta todos los productos, también los dados de baja. La confirmación de la baja del descuento cuenta solo los que no están dados de baja, porque a los otros ya no se les aplica. **Esto modifica D-206 del paso 7.**
- **Permiso (D-214):** no hay un permiso propio; se controla el de ver la pantalla de descuentos. Un descuento inexistente, dado de baja o por expiración informa que no existe, y la consulta no se anuncia.
- **Nombre (D-215):** en la implementación, el autor llamó a la vista y su URL `ver_productos_plazo` (antes `productos_plazo`).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 7 CP nuevos y un caso nuevo en CP-411, con su documentación y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md) |
| Fase roja | En una copia con la vista vaciada y la cuenta de la baja sin cambiar: **8 de 12 casos fallan por su regla** (repetida con el nombre nuevo de la URL). Los que pasan se explican en el registro. | [Pruebas_FRoja_Descuentos_10.md](../pruebas/Pruebas_FRoja_Descuentos_10.md) |
| Implementación | Verificada en una copia; aprobada con el cambio del autor. | — |
| Fase verde | **994 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Descuentos_9.md](../pruebas/Pruebas_FVerde_Descuentos_9.md) |
| Mutación | 15 mutaciones, 15 detectadas. | [Pruebas_Mutacion_Descuentos_9.md](../pruebas/Pruebas_Mutacion_Descuentos_9.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/views/plazo.py` | `ver_productos_plazo` reemplaza a `productos_plazo`. Controla el permiso de ver los descuentos y que el descuento sea por plazo y no esté dado de baja (si no, la ventana de aviso común). Ordena los productos por nombre y les calcula el precio con descuento. `plazo_a_dar_de_baja` cuenta solo los productos que no están dados de baja (`Count` con filtro). |
| `apps/descuentos/urls.py` | URL `ver_productos_plazo` (`plazo/<id>/productos/`). |
| `_tabla_plazo.html` | "Ver (N)" apunta a `ver_productos_plazo`. |
| `_modal_productos_plazo.html` | Reescrita. El encabezado muestra el nombre del descuento, su porcentaje, el plazo ("del DD/MM al DD/MM de cada año") y el botón de cierre. La tabla muestra Nombre, Código, P. venta y P. con descuento, con el formato de la lista. Los productos dados de baja aparecen con la fila tachada y la aclaración. |
| `static/css/descuentos.css` | Estilos de la fila tachada y de la aclaración. |
| Pruebas | Nuevo: `apps/descuentos/tests/test_vistas_consulta_plazo.py`. En `test_vistas_baja_plazo.py`, el caso de CP-411 con un producto dado de baja. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `makemigrations --check` | Sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **994 pasan, 0 fallan, 9 omitidas** (fase verde 9). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-416 a CP-422, aprobados a partir de la fase verde 9. CP-411 vuelve a quedar aprobado, con su caso nuevo.

## 7. Próximo paso

El paso 9 del plan: el alta automática de los descuentos por expiración (CU-90).
