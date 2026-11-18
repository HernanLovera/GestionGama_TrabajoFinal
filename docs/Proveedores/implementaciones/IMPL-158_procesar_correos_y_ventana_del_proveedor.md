# IMPL-158: El botón &quot;Procesar correos&quot; y el estilo de la ventana del proveedor

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores (pestaña de proveedores y ventana de alta y modificación) |
| **Tipo de cambio** | Pedido del autor: pruebas y documentación, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (15/11/2026): las respuestas 189 a 196 (el estilo según su imagen sin cambiar los textos; el botón con el permiso de modificar proveedores, que solo procesa los correos recibidos, con el mensaje verde &quot;Se revisaron N correos.&quot;), las pruebas y la implementación |
| **Decisiones** | D-901 a D-904 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)) |
| **Pruebas** | CP-1623 a CP-1627 |
| **Documentación** | CU-27 |
| **Registros** | [Fase roja 20](../pruebas/Pruebas_FRoja_Proveedores_20.md), [fase verde 14](../pruebas/Pruebas_FVerde_Proveedores_14.md), [mutación 13](../pruebas/Pruebas_Mutacion_Proveedores_13.md) |

---

## 1. El pedido

- Para las exposiciones: revisar en el momento la casilla de los catálogos, sin esperar a la revisión programada de cada 5 minutos (también en el servidor).
- La ventana de alta y modificación del proveedor se veía mal: el recuadro del catálogo compartía la fila con su etiqueta y las etiquetas largas no entraban.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/urls.py` | `catalogos/procesar/` (`proveedores:procesar_correos`). |
| `apps/proveedores/views/proveedores.py` | `procesar_correos`: con el permiso de modificar proveedores, revisa la casilla como el comando `revisar_catalogos` y recarga la pantalla con &quot;Se revisó 1 correo.&quot; / &quot;Se revisaron N correos.&quot; (verde) o por qué no se pudo revisar (error). |
| `apps/proveedores/templates/proveedores/proveedores.html` | El botón &quot;Procesar correos&quot;, debajo de &quot;Consulta de disponibilidad&quot;, en una columna con el mismo ancho. |
| `apps/proveedores/templates/proveedores/partials/_modal_proveedor.html` | La ventana con su clase propia; la línea del catálogo actual con un ícono y el nombre resaltado (los textos no cambian). |
| `static/css/proveedores.css` | La ventana de 620 px, las etiquetas en una columna de 180 px, el catálogo con la etiqueta arriba y el recuadro a todo el ancho; la columna de los botones. |
| Pruebas | `test_buzon.py`, sección 26 (CP-1623 a CP-1627). |
| Documentos | El documento de pantallas, los registros, este IMPL y, fuera del proyecto, `Cambios_pendientes_documentacion3.md` (sección 1.7). |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 20 (en el proyecto) | Fallan las 7 ejecuciones nuevas; pasan las 22 de la sección 16. |
| Fase verde 14: suite completa (en el proyecto) | **3314 pasan, 0 fallan, 7 omitidas.** |
| Mutación 13 | 9 de 9 detectados. |
| `check` y pre-commit | Sin problemas. |

## 4. Pendiente

- El autor: ver en el navegador la ventana de alta y de modificación (con y sin catálogo, y con un archivo cargado) y el botón, en modo claro y oscuro; con el `.env` local, presionar &quot;Procesar correos&quot; con un catálogo enviado.
- En el servidor no hace falta nada nuevo: usa la configuración de la casilla (`CATALOGOS_IMAP_*`) y el bloqueo en Redis.
