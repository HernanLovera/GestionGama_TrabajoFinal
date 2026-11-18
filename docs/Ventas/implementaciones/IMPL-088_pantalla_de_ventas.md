# IMPL-088: pantalla de ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas (vistas y plantillas) |
| **Tipo de cambio** | Paso 6 del plan del módulo: la primera pantalla. Pruebas nuevas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026): decisiones, pruebas, implementación (rehecha con las vistas separadas y su propia hoja de estilo) y los ajustes posteriores a la mutación |
| **Decisiones** | D-351 a D-357 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)); D-358 (en [PRUEBAS_general.md](../../general/pruebas/PRUEBAS_general.md)) |
| **Pruebas** | CP-657 a CP-681 (pantallas de ventas) y CP-684 (general) |
| **Documentación** | CU-78; CU-82 a CU-86; CU-100; RF-15 |
| **Relacionado** | [IMPL-087](../../general/implementaciones/IMPL-087_hojas_de_estilo_de_las_pantallas.md): la corrección de las hojas de estilo, hecha en medio de este paso por pedido del autor |

---

## 1. Qué se resolvió

La pantalla de ventas, en `/ventas/`, con el botón "Ventas" del menú:

- **Dos pestañas.** "Ventas" (la de inicio) y "Reservas", que por ahora solo avisa que la consulta todavía no está disponible.
- **Barra superior.** El título con el contador, el botón "Registrar venta" (visible, sin acción hasta el paso 7) y "Consultar historial de descuentos".
- **La lista.** Código, fecha y hora, cajero, total, estado y "Ver productos (N)", de la más reciente a la más antigua, de a 15. Al hacer clic, la fila se despliega con el método de pago, la ganancia, la pérdida, el comentario, el cliente y, si está anulada, la razón y las notas.
- **Filtros.** Estado, cajero (solo los que vendieron), fecha (la jornada en hora local) y método de pago, más la búsqueda por código mientras se escribe. Se combinan; un valor inválido muestra que no se encontraron ventas, sin error.
- **"Ver productos".** Una ventana con los datos de la venta y la lista de productos con sus totales, tal como se vendieron.
- **"Consultar historial de descuentos".** Todas las entradas del historial, de a 10.
- **Permiso.** Todo pide `ventas.ver_ventas` (gerente y empleado) y nada se anuncia.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-351 | Permiso `ventas.ver_ventas`; botón del menú; consultas sin anuncio. |
| D-352 | Pestañas "Ventas" y "Reservas" (con el aviso); botones y filtros solo en "Ventas". |
| D-353 | "Registrar venta" visible sin acción hasta el paso 7; a su derecha, "Consultar historial de descuentos". |
| D-354 | Lista, fila desplegable, 15 por página, el cajero por su nombre, sin resultados. |
| D-355 | Ventana "Ver productos" en dos columnas, como el HTML anterior, con la razón de la anulación y el cliente. |
| D-356 | Filtros y búsqueda; vacío equivale a "Todos"; un valor inválido no encuentra ventas. |
| D-357 | Historial de descuentos: todas las entradas, de a 10, sin filtros ni permiso propio. |
| D-358 | Cada pantalla carga solo su hoja de estilo; lo compartido, en `pantallas.css` (IMPL-087). |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Las 46 ejecuciones fallan: la dirección `ventas` no existe. Después se agregó CP-684 (2 más, con el mismo error). | [Pruebas_FRoja_Ventas_13.md](../pruebas/Pruebas_FRoja_Ventas_13.md) |
| Primera propuesta | El autor pidió separar las vistas en `views/ventas.py` e `views/historial.py`, y que la pantalla no cargue las hojas de inventario y descuentos. Lo segundo llevó a la corrección de IMPL-087. Al verificarla se corrigieron dos pruebas (el pedido "sin sesión" usaba el cliente con sesión). | — |
| Propuesta rehecha | Verificada en una copia (1723 pasan) y aprobada. | — |
| Fase verde | **1723 pasan, 0 fallan, 6 omitidas.** Después se quitaron referencias a la documentación de los comentarios del código nuevo. | [Pruebas_FVerde_Ventas_10.md](../pruebas/Pruebas_FVerde_Ventas_10.md) |
| Mutación | 30 de 33; sobreviven S03 (equivalente), S23 y T07 (pruebas que no distinguían el error). | [Pruebas_Mutacion_Ventas_10.md](../pruebas/Pruebas_Mutacion_Ventas_10.md) |
| Fase roja de los ajustes | CP-664 y CP-678 ajustados: pasan con el código correcto y fallan con T07 y S23. Además, por pedido del autor, se quitaron tres referencias viejas a la documentación en `base.html` y `descuentos.html`. | [Pruebas_FRoja_Ventas_14.md](../pruebas/Pruebas_FRoja_Ventas_14.md) |
| Fase verde | **1723 pasan, 0 fallan, 6 omitidas.** | [Pruebas_FVerde_Ventas_11.md](../pruebas/Pruebas_FVerde_Ventas_11.md) |
| Mutación | **32 de 33**; sobrevive solo S03, equivalente. | [Pruebas_Mutacion_Ventas_11.md](../pruebas/Pruebas_Mutacion_Ventas_11.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/views/` (nuevo) | `ventas.py`: la pantalla (`ventas`) y "Ver productos" (`productos_venta`); `historial.py`: el historial de descuentos (`historial_descuentos`); `__init__.py` los importa. Las cantidades se muestran sin ceros sobrantes con `formatear_decimal` de inventario. |
| `apps/ventas/urls.py` (nuevo) | `/ventas/`, `/ventas/<n>/productos/` y `/ventas/historial-descuentos/`. |
| `apps/ventas/templates/ventas/` (nuevo) | `ventas.html`; `partials/_tabla_ventas.html`, `_respuesta_filtrado.html`, `_modal_productos.html` y `_modal_historial_descuentos.html`. |
| `static/css/ventas.css` | Ya existía (del prototipo): ahora tiene solo lo propio de la pantalla, con las reglas de la fila de cada venta; se quitaron las del botón de anular (vuelven en el paso 9). |
| `apps/usuarios/servicios.py` | El permiso `ventas.ver_ventas`. |
| `config/urls.py`, `templates/partials/sidebar.html` | La dirección y el botón "Ventas" del menú, que estaban comentados; el botón controla el permiso. |
| `templates/base.html`, `descuentos.html` | Sin las referencias a la documentación en sus comentarios. |
| Pruebas | `apps/ventas/tests/test_vistas_ventas.py`, `test_vistas_detalle.py`, `test_vistas_historial.py` y los datos de las pantallas en `conftest.py`; CP-684 en `apps/comun/tests/test_estilos.py`. |

Sin cambios en la base de datos: no hay migraciones.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1723 pasan, 0 fallan, 6 omitidas.** Cobertura de las vistas y las direcciones de ventas: 100 %. |
| Base real | No aplica: no hay migraciones. |
| Verificación manual | A cargo del autor: desplegar las filas, "Limpiar filtros", las ventanas "Ver productos" e historial, las dos pestañas y el aspecto en una ventana angosta. Hacen falta ventas en la base: se cargarán con `poblar_ventas` (paso 11) o, antes, registrándolas desde la pantalla del paso 7. |
