# Pruebas — Fase verde 7 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Notificaciones: la ventana sin la línea de las demás ventanas (D-1279) y el panel sin la pantalla de carga (D-1280) |
| **Pruebas** | Las del módulo de notificaciones; detalle de CP-2209, CP-2211 y CP-2218 |
| **Documentos de pruebas** | [PRUEBAS_notificaciones_panel.md](PRUEBAS_notificaciones_panel.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Notificaciones_7.md](Pruebas_FRoja_Notificaciones_7.md) |
| **Implementación** | [IMPL-216](../implementaciones/IMPL-216_ventana_y_pantalla_de_carga_del_panel.md) |
| **Cambios en el proyecto** | El cambio, aprobado por el autor (respuesta 1179): la marca `data-sin-carga` en las pestañas, la lista del panel, &quot;Ver más&quot; y cada notificación; y la regla de estilo que quita la línea de la ventana de la notificación. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/notificaciones`. A pedido del autor, esta vez solo las pruebas del módulo: el cambio son marcas y estilo de las plantillas del panel, sin código de Python. `manage.py check` no encuentra problemas; los hooks no tienen archivos de Python que revisar.

**60 pasan, ninguna falla y ninguna omitida.** Pasan las 3 que fallaban en la fase roja. La línea de la ventana (D-1279) es solo de estilo: la verifica el autor a la vista.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2209 (&quot;Ver más&quot;) | pasa |
| CP-2211 (abrir una notificación) | pasa |
| CP-2218 (las pestañas y la lista) | pasa |
| El resto del módulo | pasan, sin cambios |

## Corrección (24/11/2026)

Al verificarla a la vista, el autor vio que la ventana seguía con la línea. Causa: `base.html` carga `notificaciones.css` antes que `modales.css`, y las reglas de la ventana (`.notif-ventana`) tenían la misma prioridad que las de la caja de las ventanas (`.modal-caja`), así que ganaban las de `modales.css`; tampoco se aplicaba el ancho de 380 px. Las reglas pasaron a nombrar las dos clases (`.modal-caja.notif-ventana`), con un comentario que lo explica (respuesta del autor 1180). Es solo de estilo: las pruebas no cambian; se verifica a la vista.
