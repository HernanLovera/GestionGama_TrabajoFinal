# IMPL-078: ventana del historial de un producto (CU-120)

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario (vista, URL, plantillas y estilos) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (25/10/2026): decisiones, pruebas, implementación y estilos nuevos |
| **Decisiones** | D-289 a D-292 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-551 a CP-557, en `apps/inventario/tests/test_vistas_historial.py` |
| **Documentación** | CU-120, CU-121; MR `HistorialProducto` |

---

## 1. Qué se resolvió

CU-120, "Ver historial (Producto)". Desde cada fila del inventario se abre una ventana con el historial de cambios del producto que registra CU-121 (IMPL-077).

## 2. Decisiones del autor

- **D-289. Botón:** en cada fila (empaquetado o fraccionado), justo a la derecha del nombre, con el ícono de un reloj con una flecha que gira hacia atrás. Presionarlo no despliega la fila.
- **D-290. Ventana:**
  - **Título:** "Historial de cambios de N", con el nombre actual del producto, y debajo su código.
  - **Orden:** de la entrada más reciente a la más vieja.
  - **Columnas:** las del historial sin los identificadores (Fecha y hora, Tipo, Código, Nombre, Categoría, Marca, Tamaño, Modelo, P. compra, P. venta, Umbral y Reposición).
  - **Formato:** fechas DD/MM/AAAA HH:MM; precios como en la pantalla del inventario; una raya (—) en los datos que no tiene un fraccionado.
  - **Paginación:** de a 10 entradas, con la página actual, el total y los botones de la anterior y la siguiente, que no cierran la ventana. Una página que no existe muestra la más cercana.
- **D-291. Acceso:** solo la sesión iniciada, sin permiso propio. No se controla la baja. Un producto inexistente se informa. La consulta no se anuncia.
- **D-292. Nombres:** la URL `historial_producto` (`productos/<id>/historial/`), el contexto `producto` y `entradas`, y el parámetro `page`.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 7 CP nuevos con su documentación. Aprobados por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md), sección 21 |
| Fase roja | En una copia, con la URL como pieza vacía y sin el botón: **fallan los 8 casos**. | [Pruebas_FRoja_Inventario_38.md](../pruebas/Pruebas_FRoja_Inventario_38.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1265 pasan, 0 fallan, 7 omitidas**. | [Pruebas_FVerde_Inventario_39.md](../pruebas/Pruebas_FVerde_Inventario_39.md) |
| Mutación | 18 mutaciones, 18 detectadas, cada una por un caso de su regla. | [Pruebas_Mutacion_Inventario_21.md](../pruebas/Pruebas_Mutacion_Inventario_21.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/historial.py` | Nuevo. La vista `historial_producto`: pide la sesión, informa si el producto no existe y entrega la página de sus entradas, de la más reciente a la más vieja, de a 10. |
| `apps/inventario/views/__init__.py` | Importa la vista nueva. |
| `apps/inventario/urls.py` | La URL `historial_producto`. |
| `apps/inventario/templates/inventario/partials/_modal_historial.html` | Nueva. La ventana: título, código, tabla, paginación y botón Cerrar. |
| `apps/inventario/templates/inventario/partials/_tabla_productos.html` | El botón del historial a la derecha del nombre. Es un botón de ícono, así que no despliega la fila. |
| `static/css/inventario.css` | `.btn-icono.historial`: más chico, sin borde y resaltado al pasar el mouse. |
| `static/css/modales.css` | `.modal-caja-historial` (hasta 1100px), `.tabla-historial-envoltorio` (desplazamiento a lo ancho), `.tabla-historial` (celdas en una línea) y `.paginacion-historial`. |
| Pruebas | Nuevo: `apps/inventario/tests/test_vistas_historial.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; no hay migraciones nuevas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1265 pasan, 0 fallan, 7 omitidas** (fase verde 39). |
| Mutación | En M06 (el precio de venta sin formato) se esperaba también CP-554, pero 22,40 se ve igual con y sin el formato porque no tiene separador de miles; se corrigió lo esperado. La detecta CP-553, que espera 2.240,00. |
| Verificación manual | A cargo del autor: la posición y el aspecto del botón, que no despliegue la fila, el ancho de la ventana y los botones de la paginación. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-551 a CP-557 quedan aprobados a partir de la fase verde 39.
