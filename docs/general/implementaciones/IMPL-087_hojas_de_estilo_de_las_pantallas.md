# IMPL-087: hojas de estilo de las pantallas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Alcance** | Hojas de estilo de las pantallas de inventario y descuentos (y, después, ventas) |
| **Tipo de cambio** | Corrección aparte, pedida por el autor durante el paso 6 de ventas: pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026): decisión, pruebas e implementación |
| **Decisiones** | D-358 (en [PRUEBAS_general.md](../pruebas/PRUEBAS_general.md)) |
| **Pruebas** | CP-682 y CP-683 (general, sección 3) |

---

## 1. Qué se resolvió

La pantalla de descuentos cargaba `inventario.css` para usar su barra superior, sus filtros, su tabla y su paginación. Venía del prototipo visual y nunca se había revisado. El autor lo marcó como incoherente al revisar la pantalla de ventas, que iba a hacer lo mismo.

Ahora lo que comparten las pantallas de listas está en `static/css/pantallas.css`, que carga `base.html`. Cada pantalla carga solo su propia hoja.

## 2. Decisión del autor

| D | Resumen |
|---|---|
| D-358 | `pantallas.css` (barra superior y contador, botones, panel, filtros, tabla, fila desplegable, estado vacío, paginación y pestañas), cargado desde `base.html` después de `modales.css`. Cada pantalla carga solo su hoja y nunca la de otro módulo. Las reglas se mueven sin cambiar su contenido ni su prioridad. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | CP-682 y CP-683 fallan: `pantallas.css` no existe y descuentos carga `inventario.css`. | [Pruebas_FRoja_General_3.md](../pruebas/Pruebas_FRoja_General_3.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1675 pasan, 6 omitidas.** Fallan solo las 46 pruebas del paso 6 de ventas, que siguen en su fase roja. | [Pruebas_FVerde_General_3.md](../pruebas/Pruebas_FVerde_General_3.md) |
| Mutación | **6 de 6 detectadas.** | [Pruebas_Mutacion_General_3.md](../pruebas/Pruebas_Mutacion_General_3.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `static/css/pantallas.css` | Nuevo (820 líneas): las reglas generales de `inventario.css` y las pestañas de `descuentos.css`, con sus comentarios. Los comentarios que hablaban solo de inventario se ajustaron para describir lo general. |
| `static/css/inventario.css` | De 1123 a 364 líneas: queda lo propio (la fórmula, la cascada de categorías, el stock, la fila del producto, los indicadores, el botón del historial, la animación de carga de la tabla). |
| `static/css/descuentos.css` | De 342 a 302 líneas: sin las pestañas. |
| `templates/base.html` | Carga `pantallas.css` después de `modales.css`; se actualizó el comentario del orden de las hojas. |
| `apps/descuentos/templates/descuentos/descuentos.html` | Ya no carga `inventario.css`; su comentario dice de dónde sale cada estilo. |
| Pruebas | `apps/comun/tests/test_estilos.py` (nuevo). |

**Cómo se separaron las reglas.**
- Un script clasificó cada regla según las clases que usa y movió cada regla con los comentarios que la preceden.
- Antes de escribir los archivos comprobó que las 192 reglas quedaran exactamente una vez entre las tres hojas, con el mismo contenido.
- La única regla que cambió de forma es la agrupada `.campo-buscar, .campo-tipobusqueda` del bloque para pantallas chicas. Se separó en dos reglas con las mismas propiedades: la primera es general y la segunda, de inventario.
- Otra comprobación buscó reglas que pudieran cambiar de prioridad (una regla que queda, antes que una movida, que apunte a lo mismo con la misma especificidad). Encontró tres casos del ícono de la alerta de stock frente a otros íconos. Ninguno es real, porque ese ícono nunca está dentro de los otros elementos.

Sin cambios en la base de datos ni en el código Python.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit | Pasan. |
| `pytest --create-db` | **1675 pasan, 6 omitidas**; fallan solo las 46 pruebas pendientes del paso 6 de ventas. |
| Verificación manual | A cargo del autor: las pantallas de inventario y descuentos deben verse igual que antes (barra superior y fórmula, filtros, también en una ventana angosta, filas desplegables, tabla, paginación y pestañas). |

## 6. Pendiente

- Corrección aparte, acordada con el autor: en `inventario.css`, la regla de `.formula-detalle` (el texto debajo de la fórmula) está solo dentro del bloque para pantallas de menos de 600 px, así que en pantallas normales ese texto no tiene estilo propio.
