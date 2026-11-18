# IMPL-036: los filtros se actualizan sin recargar después del alta o la baja de una clasificación

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas) |
| **Tipo de cambio** | Pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/10/2026): enfoque, plantilla nueva, pruebas, D-103 e implementación |
| **Decisiones** | D-103 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-177 a CP-180 (18 casos) |
| **Documentación** | CU-07 a CU-22 |

---

## 1. Qué se resolvió

Error encontrado por el autor: después de dar de alta una clasificación, no aparecía en los filtros de la pantalla del inventario hasta recargar la página. Al aplicar un filtro se actualizaba la categoría, pero no la marca, el modelo ni el tamaño.

**Causa:**
- El modal de clasificaciones actualizaba solo su propia lista.
- Los desplegables de los filtros se armaban una sola vez, al cargar la página.
- La respuesta al filtrar traía la cascada de categorías, pero no la grilla de marca, modelo, estado y tamaño.

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-103 | Cuando el alta o la baja de una clasificación se realiza, su respuesta avisa a la pantalla con el evento de HTMX `clasificacionesActualizadas` (encabezado `HX-Trigger`); si no se realiza, no avisa. El formulario de filtros escucha ese aviso y vuelve a pedir la lista con los filtros elegidos. La respuesta al filtrar trae, además de lo indicado en D-102, la grilla de marca, modelo, estado y tamaño (id `filtro-atributos`), marcada para reemplazar a la de la pantalla. |

**Plantilla nueva o fragmento:** se evaluaron dos formas de no duplicar el HTML de la grilla:
- una plantilla aparte;
- un fragmento dentro de `inventario.html` (`{% partialdef %}`, de Django 6).

El autor eligió la plantilla aparte, por coherencia con el resto del proyecto.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 4 CP, 18 casos, aprobados por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (sección 10) |
| Fase roja | En el proyecto, sin código previo que vaciar: fallan los 10 casos de CP-177, CP-179 y CP-180, cada uno por su regla. Pasan los 8 de CP-178, que verifican que algo no ocurra. | [Pruebas_FRoja_Inventario_23.md](../pruebas/Pruebas_FRoja_Inventario_23.md) |
| Implementación | Presentada al autor y aprobada (sección 4). | — |
| Fase verde | **462 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_24.md](../pruebas/Pruebas_FVerde_Inventario_24.md) |
| Mutación | 11 mutaciones, **las 11 detectadas**. **Los 18 casos fallan con una mutación de su propia regla**, incluidos los 8 de CP-178, que pasaban en la fase roja. | [Pruebas_Mutacion_Inventario_6.md](../pruebas/Pruebas_Mutacion_Inventario_6.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/clasificaciones.py` | Cuando el alta o la confirmación de la baja se realizan, la respuesta lleva `HX-Trigger: clasificacionesActualizadas`. |
| `apps/inventario/templates/inventario/inventario.html` | El formulario de filtros también se dispara con `clasificacionesActualizadas from:body`, y el comentario del formulario lo explica. La grilla de filtros se reemplazó por el include de su plantilla. |
| `apps/inventario/templates/inventario/partials/_filtro_atributos.html` (nueva) | La grilla de marca, modelo, estado y tamaño, igual que estaba, con `id="filtro-atributos"`. Lleva `hx-swap-oob` cuando viaja en la respuesta al filtrar. |
| `apps/inventario/templates/inventario/partials/_respuesta_filtrado.html` | Incluye también la grilla. |
| `apps/inventario/views/inventario.py` | Las opciones de marca, modelo, tamaño y estado van también en la respuesta al filtrar. La fórmula sigue yendo solo en la página completa. |
| Pruebas | CP-177 y CP-178 en `test_vistas_clasificaciones.py`; CP-179 y CP-180 en `test_vistas_inventario.py`. |

## 5. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 24. Resultado: 171 aprobados y 9 pendientes (integraciones con módulos todavía no implementados).

## 6. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **462 pasan, 0 fallan, 12 omitidas** (fase verde 24). |
| `ruff check` (archivos modificados) | Sin observaciones. |

## 7. Próximo paso

Paso 3: el alta de productos, con el acuerdo del autor.
