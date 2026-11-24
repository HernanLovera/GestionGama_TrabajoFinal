# IMPL-216: la ventana de la notificación y la pantalla de carga del panel

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Notificaciones (el panel) |
| **Tipo de cambio** | Dos ajustes del panel pedidos por el autor al revisarlo: decisiones, pruebas, fase roja, cambio (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (24/11/2026): las respuestas 1174 a 1176; el documento (1177); las pruebas y sus ayudas (1178, con el pedido de correr solo las pruebas necesarias); el cambio (1179). |
| **Decisiones** | D-1279 y D-1280 ([PRUEBAS_notificaciones_panel.md](../pruebas/PRUEBAS_notificaciones_panel.md)) |
| **Pruebas** | CP-2209, CP-2211 y CP-2218 (`apps/notificaciones/tests/test_panel.py`) |

---

## 1. Qué se resolvió

- **La ventana de la notificación ya no lleva la línea de color de acento** que las ventanas del sistema tienen arriba. Las demás ventanas la conservan.
- **El panel ya no muestra la pantalla de carga** (la de los tornillos) en ninguno de sus pedidos: la lista al abrirlo, las pestañas, &quot;Ver más&quot; y abrir una notificación. Antes aparecía cuando la respuesta tardaba más de un instante.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `templates/partials/notificaciones.html` | `data-sin-carga` en las cuatro pestañas y en la lista del panel. |
| `apps/notificaciones/templates/notificaciones/partials/_lista.html` | `data-sin-carga` en &quot;Ver más&quot;. |
| `apps/notificaciones/templates/notificaciones/partials/_item.html` | `data-sin-carga` en cada notificación. |
| `static/css/notificaciones.css` | La ventana de la notificación, sin la línea de arriba. |
| Pruebas | `apps/notificaciones/tests/test_panel.py`: las ayudas `sin_carga` y `boton_ver_mas`, y la marca en CP-2209, CP-2211 y CP-2218. |
| Documentos | D-1279 y D-1280 en [PRUEBAS_notificaciones_panel.md](../pruebas/PRUEBAS_notificaciones_panel.md), con los resultados esperados de esos tres casos. |

## 3. Registros

- [Pruebas_FRoja_Notificaciones_7.md](../pruebas/Pruebas_FRoja_Notificaciones_7.md): 3 fallan y 12 pasan (las del panel).
- [Pruebas_FVerde_Notificaciones_7.md](../pruebas/Pruebas_FVerde_Notificaciones_7.md): las 60 del módulo pasan (a pedido del autor, solo las del módulo).
- [Pruebas_Mutacion_Notificaciones_7.md](../pruebas/Pruebas_Mutacion_Notificaciones_7.md): 4 de 4 detectados.

## 4. Pendiente

- **Verificar a la vista** la ventana sin la línea (recargar la página con Ctrl+F5 para tomar el estilo nuevo).
- **Paso 9:** el despliegue del módulo.

## Corrección (24/11/2026)

Al verificarla a la vista, el autor vio que la ventana seguía con la línea. Causa: `base.html` carga `notificaciones.css` antes que `modales.css`, y las reglas de la ventana (`.notif-ventana`) tenían la misma prioridad que las de la caja de las ventanas (`.modal-caja`), así que ganaban las de `modales.css`; tampoco se aplicaba el ancho de 380 px. Las reglas pasaron a nombrar las dos clases (`.modal-caja.notif-ventana`), con un comentario que lo explica (respuesta del autor 1180). Es solo de estilo: las pruebas no cambian; se verifica a la vista.
