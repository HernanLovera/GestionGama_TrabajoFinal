# IMPL-177: confirmar la llegada de un pedido

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (confirmar la llegada); inventario (CP-112, la carga de lotes al recibir) |
| **Tipo de cambio** | Paso del plan del módulo (orden del 20/11): decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 618 a 625, los documentos, las pruebas y la implementación |
| **Decisiones** | D-1018 a D-1021 ([PRUEBAS_pedidos_pantallas.md](../pruebas/PRUEBAS_pedidos_pantallas.md)) |
| **Pruebas** | CP-1902 a CP-1910 (`apps/pedidos/tests/test_vistas_llegada.py`); CP-1910 es el recorrido completo de CU-103; CP-112 (`apps/inventario/tests/test_models.py`), sin la omisión |
| **Documentación** | CU-103, CO-117, CO-118, RF-22, CU-91, DEP-07b |

---

## 1. Qué se resolvió

- **&quot;Confirmar llegada&quot;** de cada pedido pendiente abre la ventana: la pregunta y los productos con las cantidades que se les van a sumar, en el orden del pedido, sin precios. &quot;Cancelar&quot; y la X cierran sin cambiar nada.
- **Al confirmar**, el pedido se recibe (`Pedido.recibir`, del paso 1): pasa a recibido con la fecha y hora y el stock de cada producto aumenta, con su estado recalculado. Se anuncia &quot;Llegada de pedido&quot; y la pantalla se recarga con el mensaje.
- **Los productos que vencen:** las cargas de lotes (las automáticas de inventario) se abren solas, en cadena y en el orden del pedido; después de la última, la pantalla de pedidos. Sin el permiso de cargar lotes no se abren y se avisa qué quedó por cargar.
- **Lo que no se puede confirmar** (sin el permiso, un pedido que no existe o que ya no está pendiente) se informa en la ventana de aviso; una falla inesperada no cambia nada.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/views/llegada.py`, `views/__init__.py` | Nuevo: `confirmar_llegada` y `aplicar_llegada` (usan `aviso()` de `views/crear.py`). |
| `apps/pedidos/urls.py` | Las direcciones `pedidos/<id>/llegada/` y `pedidos/<id>/llegada/aplicar/`. |
| `apps/pedidos/templates/pedidos/partials/_modal_confirmar_llegada.html` | Nueva: la ventana. |
| `apps/pedidos/templates/pedidos/partials/_tabla_pedidos.html` | &quot;Confirmar llegada&quot; abre la ventana. |
| Pruebas | Nuevo: `test_vistas_llegada.py`; CP-112 en `apps/inventario/tests/test_models.py`, sin la omisión. |
| Documentos | D-1018 a D-1021, CP-1902 a CP-1910, CP-112 aprobado, el recorrido CP-1910 en `Casos_recorrido_por_CU.md` y el cambio al TF (CU-103) en `Cambios_pendientes_documentacion3.md`. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_5.md](../pruebas/Pruebas_FRoja_Pedidos_5.md): 13 fallan.
- [Pruebas_FVerde_Pedidos_5.md](../pruebas/Pruebas_FVerde_Pedidos_5.md): la suite completa, 3720 pasan, ninguna falla, 3 omitidas.
- [Pruebas_Mutacion_Pedidos_5.md](../pruebas/Pruebas_Mutacion_Pedidos_5.md): 19 de 20 detectados; V14 (el orden de los avisos de lo que queda por cargar) aceptado por el autor.

## 4. Problemas y cambios durante el trabajo

- **A quién le llega el anuncio** (respuesta 619): el autor quiere que le llegue al usuario que confirmó y al gerente, y que todo cambio del sistema le llegue al gerente en una pestaña privada suya. Queda para el módulo de notificaciones (624); no se cambió nada de los anuncios.

## 5. En el servidor

Nada especial: sin migración ni archivos de estilos nuevos.

## 6. Pendiente

- Probar en el navegador la llegada de un pedido con productos que vencen (la cadena de cargas de lotes).
- El siguiente paso del plan: confirmar el rechazo (CU-104).
