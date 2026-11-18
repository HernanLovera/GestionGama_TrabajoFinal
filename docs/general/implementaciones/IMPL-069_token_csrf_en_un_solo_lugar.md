# IMPL-069: el token CSRF en un solo lugar

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Todo el sistema: la plantilla base, el botón del tema y las pantallas de descuentos que declaraban el token |
| **Tipo de cambio** | Corrección general: pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/10/2026): la decisión, las pruebas, la fila de cambios al TF y la implementación |
| **Decisiones** | D-249 (en [PRUEBAS_general.md](../pruebas/PRUEBAS_general.md)) |
| **Pruebas** | CP-473 a CP-475, en `apps/comun/tests/test_csrf.py` |

---

## 1. Qué se resolvió

Django exige el token CSRF en todo pedido que modifica datos. Un formulario lo envía con su `{% csrf_token %}`, pero un botón de HTMX que no está dentro de un formulario no envía nada. Así fue como la cruz del alta automática del descuento por expiración (paso 9) recibía 403. Algunas pantallas habían resuelto lo mismo declarando el token por su cuenta: los botones Activar y Desactivar de la pestaña por plazo y la ventana para modificar los lotes.

El error no apareció en las pruebas porque el cliente de pruebas común de Django no controla el token. Las pruebas nuevas usan uno que sí lo controla.

## 2. Decisión del autor

**D-249.** El token se declara una sola vez, en `<body>` de `templates/base.html`, y lo heredan todos los pedidos de HTMX de la página, también los de las ventanas que se cargan después.

- Se quitan las declaraciones repetidas de las pantallas.
- El botón del tema, que usa JavaScript sin HTMX, toma el token del mismo lugar en lugar de leerlo de la cookie. Así deja de depender de cómo se configure la cookie: con `CSRF_COOKIE_HTTPONLY` o `CSRF_USE_SESSIONS`, el tema dejaría de guardarse sin mostrar ningún error.
- Los formularios conservan su `{% csrf_token %}`.

En "Cambios a realizar en la documentación del TF" se agregó un requisito no funcional general de protección de las operaciones.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 3 CP nuevos con su documentación y una fila de cambios al TF. Aprobados por el autor. | [PRUEBAS_general.md](../pruebas/PRUEBAS_general.md), sección 2 |
| Fase roja | En una copia sin cambios en el código: **2 de 3 fallan por su regla**. CP-475 pasa: la protección ya estaba activa. | [Pruebas_FRoja_General_2.md](../pruebas/Pruebas_FRoja_General_2.md) |
| Implementación | Verificada en una copia (1111 pasan, más una prueba aparte del guardado del tema con el token de la página) y aprobada. | — |
| Fase verde | **1111 pasan, 0 fallan, 10 omitidas**. | [Pruebas_FVerde_General_2.md](../pruebas/Pruebas_FVerde_General_2.md) |
| Mutación | 5 mutaciones, 5 detectadas. | [Pruebas_Mutacion_General_2.md](../pruebas/Pruebas_Mutacion_General_2.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `templates/base.html` | `<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>`, con un comentario que lo explica. `alternarTema` toma el token de `<body>`; antes controla si hay una dirección donde guardar el tema, que no la hay en la pantalla de inicio de sesión. Se eliminó `obtenerCookie`, que no tenía otro uso. |
| `apps/descuentos/templates/descuentos/partials/_tabla_plazo.html` | Se quitaron los `hx-headers` de Activar y Desactivar. |
| `apps/descuentos/templates/descuentos/partials/_modal_modificar_lotes.html` | Se quitó el `hx-headers` de la raíz y su explicación en el comentario. |
| Pruebas | Nuevo: `apps/comun/tests/test_csrf.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1111 pasan, 0 fallan, 10 omitidas** (fase verde 2 general). |
| Verificación manual | A cargo del autor: la cruz del alta automática del descuento por expiración, que cancela sin error; el cambio de tema, que se ve al instante y se mantiene al recargar y al volver a iniciar sesión. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-473 a CP-475 quedan aprobados a partir de la fase verde 2 general.

## 7. Próximo paso

El paso 11c del módulo de descuentos: las aperturas automáticas de la carga de lotes.
