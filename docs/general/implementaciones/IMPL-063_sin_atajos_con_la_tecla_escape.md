# IMPL-063: sin atajos con la tecla Escape

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Plantillas y archivos estáticos comunes del proyecto (afecta a todas las pantallas) |
| **Tipo de cambio** | Se quitó código heredado, por decisión del autor |
| **Aprobado por** | Autor del proyecto (21/10/2026) |
| **Decisiones** | D-227 (en [PRUEBAS_general.md](../pruebas/PRUEBAS_general.md); hasta el 22/10/2026 estaba en el documento de pantallas de descuentos) |
| **Pruebas** | Ninguna nueva: es comportamiento de la página (JavaScript), que las pruebas no ejecutan. Se verifica a mano. |

---

## 1. Qué se resolvió

Al cerrar el paso 9 apareció que la tecla Escape cerraba cualquier ventana del sistema sin avisar al servidor. En la ventana del alta automática del descuento por expiración eso dejaba el pedido a medias: no se informaba que el descuento no se creó, no se abría la ventana del fraccionado y la pantalla no se recargaba.

Ese comportamiento venía del código anterior a las pruebas (commit `9c55880`, 20/08/2026) y no figuraba en la documentación ni en las decisiones. Había otras tres reacciones a Escape del mismo origen. El autor decidió quitar las cuatro.

## 2. Qué se quitó

| Archivo | Reacción a Escape quitada | Cómo se cierra ahora |
|---|---|---|
| `templates/base.html` | Cerraba la ventana abierta (`cerrarModal()`). | Con sus botones. `cerrarModal()` se conserva porque la usan. |
| `templates/partials/notificaciones.html` | Cerraba el panel de notificaciones. | Con un clic fuera del panel o en su botón. |
| `static/js/cargando.js` | Ocultaba la pantalla de carga. | Al terminar de cargar la página o al volver atrás. |
| `static/js/tooltip.js` | Ocultaba el globo de ayuda. | Al sacar el mouse o el foco. |

Los archivos conservan sus fines de línea (CRLF). Las versiones anteriores quedaron respaldadas en el scratchpad de la sesión.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Búsqueda de "Escape" en plantillas y JavaScript del proyecto | Sin resultados. |
| `pytest --create-db` | **1031 pasan, 0 fallan, 9 omitidas** (sin cambios respecto de la fase verde 10 de descuentos). |
| Verificación manual | A cargo del autor: con una ventana o el panel de notificaciones abiertos, presionar Escape no los cierra. |

## 4. Próximo paso

El paso 10 del plan de descuentos: el alta manual del descuento por expiración (CU-119, CO-134 y CO-135).
