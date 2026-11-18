# IMPL-068: la fecha del lote en un calendario y el aviso de la tabla (corrección del paso 11b)

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos (formulario del lote, ventana de modificación, pestaña por expiración y estilos) |
| **Tipo de cambio** | Corrección: pruebas modificadas y nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/10/2026): las dos correcciones, las pruebas, la implementación y la eliminación de los estilos de la gestión de lotes anterior |
| **Decisiones** | D-248, que modifica D-239 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-461 (cambian dos datos) y CP-472 (nuevo), en `apps/descuentos/tests/test_vistas_lotes.py`. Las demás pruebas de los lotes envían la fecha como AAAA-MM-DD, sin cambiar lo que esperan. |
| **Documentación** | CU-91 paso 3 y paso 4; D-235, D-239, D-248 |

---

## 1. Qué se resolvió

Al revisar el paso 11b, el autor pidió dos correcciones:

- **El aviso de unidades por cargar quedaba mal ubicado.** La columna "Lotes" es angosta: el triángulo y "Ver (N)" no entraban en la misma línea y el botón pasaba a la de abajo.
- **La fecha del lote se escribía a mano** como DD/MM/AAAA. El autor prefirió elegirla en un calendario.

## 2. Decisión del autor

**D-248** modifica D-239. La fecha se elige en el calendario del navegador (`<input type="date">`), que:

- muestra la fecha como DD/MM/AAAA;
- empieza en hoy y no ofrece días pasados;
- envía la fecha como AAAA-MM-DD.

El servidor vuelve a validar la fecha, porque el pedido puede armarse a mano:

- una fecha vacía, con otro formato o inexistente se informa en su campo;
- una fecha anterior a hoy se rechaza, como en D-239.

Si el lote tiene un error, el calendario conserva la fecha elegida.

El TF no fija el formato de entrada en CU-91, así que no hace falta una fila en "Cambios a realizar en la documentación del TF". Los CU de filtros dicen "selecciona la fecha (en formato DD/MM/AAAA)", y eso coincide con cómo muestra la fecha el calendario.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | La ayuda que presiona "+" envía la fecha como AAAA-MM-DD. CP-461 cambia dos datos: `31/01/2027` (otro formato) y `2027-02-31` (no existe). Se agrega CP-472. Aprobadas por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md), sección 16 |
| Fase roja | En una copia sin cambios en el código: **15 de 41 fallan**, todas por la regla nueva (el sistema rechaza AAAA-MM-DD y la fecha no se elige en un calendario). | [Pruebas_FRoja_Descuentos_15.md](../pruebas/Pruebas_FRoja_Descuentos_15.md) |
| Implementación | Verificada en una copia (1108 pasan) y aprobada. | — |
| Fase verde | **1108 pasan, 0 fallan, 10 omitidas**. | [Pruebas_FVerde_Descuentos_14.md](../pruebas/Pruebas_FVerde_Descuentos_14.md) |
| Mutación | 6 mutaciones, 6 detectadas, cada una por el caso de su regla. | [Pruebas_Mutacion_Descuentos_14.md](../pruebas/Pruebas_Mutacion_Descuentos_14.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/forms.py` | En `LoteForm`, `fecha` pasa a ser un campo de fecha que solo acepta AAAA-MM-DD. Con otro formato o inexistente da "Elija una fecha válida."; vacía sigue dando "Ingrese la fecha de vencimiento.". `clean_fecha` solo controla que no sea anterior a hoy. Se quitaron la expresión regular, `strptime` y los mensajes de formato y de fecha inexistente. |
| `_modal_modificar_lotes.html` | El campo de la fecha es `type="date"` con `min` en la fecha de hoy (`{% now 'Y-m-d' %}`) y conserva el valor elegido. |
| `_tabla_expiracion.html` | El aviso y "Ver (N)" van dentro de `<span class="celda-lotes">`. |
| `static/css/descuentos.css` | `.celda-lotes` y la nueva posición del aviso: pegado a la izquierda del botón y fuera de su ancho, así "Ver (N)" queda centrado y alineado en todas las filas. El calendario tiene 140 px de ancho y, en el tema oscuro, `color-scheme: dark`, para que el ícono no quede negro sobre el fondo oscuro. |
| `static/css/modales.css` | Se quitaron los estilos de la gestión de lotes anterior, que ninguna plantilla usaba: `.lote-carga`, `#btn-agregar-lote` y `.lote-disponible`. |
| Pruebas | `apps/descuentos/tests/test_vistas_lotes.py`: la ayuda `agregar`, los datos de CP-461 y CP-472. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1108 pasan, 0 fallan, 10 omitidas** (fase verde 14). |
| Verificación manual | A cargo del autor: la posición del aviso en la tabla, el calendario en los dos temas y que no ofrezca días pasados. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-449 a CP-466 y CP-472 quedan aprobados a partir de la fase verde 14. Siguen pendientes CP-435 y CP-447, que se resuelven en 11c.

## 7. Próximo paso

La corrección general del token CSRF en `base.html` (D-249, IMPL-069), que también arregla la cruz del alta automática del paso 9. Después, 11c.
