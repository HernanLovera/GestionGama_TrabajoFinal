# IMPL-178: confirmar el rechazo de un pedido

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (confirmar el rechazo) |
| **Tipo de cambio** | Paso del plan del módulo (orden del 20/11): decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 626 a 635, los documentos, las pruebas y la implementación |
| **Decisiones** | D-1022 a D-1026 ([PRUEBAS_pedidos_pantallas.md](../pruebas/PRUEBAS_pedidos_pantallas.md)) |
| **Pruebas** | CP-1911 a CP-1921 (`apps/pedidos/tests/test_vistas_rechazo.py`); CP-1921 es el recorrido completo de CU-104 |
| **Documentación** | CU-104, CO-119, CO-120, RF-22 |

---

## 1. Qué se resolvió

- **&quot;Rechazar pedido&quot;** de cada pedido pendiente abre la ventana: la pregunta, los productos con sus cantidades, la razón en un desplegable (&quot;Seleccione la razón...&quot; y las cuatro) y la aclaración opcional de hasta 200 caracteres, con su contador. &quot;Cancelar&quot; y la X cierran sin cambiar nada.
- **Lo que se controla** (`RechazoPedidoForm`): la razón, obligatoria y una de las cuatro; la aclaración, sin los espacios de los extremos y de hasta 200 caracteres. Con un error, la ventana vuelve con lo elegido y escrito.
- **Al confirmar**, el pedido se rechaza (`pedido.rechazar`, del paso 1) sin tocar el stock; se anuncia &quot;Rechazo de pedido&quot; y la pantalla se recarga con el mensaje.
- **La reposición no concretada** (CU-104 excepción 6): si productos del pedido siguen por debajo de su umbral, un anuncio solo para el gerente y un correo en el momento al gerente; si el correo falla, el rechazo queda hecho y se avisa en la pantalla. No se inicia la reposición automática.
- **Con esto, los tres botones de la tabla** (&quot;Ver&quot;, &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot;) funcionan.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/forms.py` | `RechazoPedidoForm`. |
| `apps/pedidos/views/rechazo.py`, `views/__init__.py` | Nuevo: `confirmar_rechazo` y `aplicar_rechazo` (usan `aviso()` de `views/crear.py`; el gerente se busca como en proveedores: el usuario activo con el rol de gerente). |
| `apps/pedidos/urls.py` | Las direcciones `pedidos/<id>/rechazo/` y `pedidos/<id>/rechazo/aplicar/`. |
| `apps/pedidos/templates/pedidos/partials/_modal_rechazar_pedido.html` | Nueva: la ventana. |
| `apps/pedidos/templates/pedidos/partials/_tabla_pedidos.html` | &quot;Rechazar pedido&quot; abre la ventana. |
| `static/css/pedidos.css` | La aclaración con su contador y los errores de cada campo. |
| Pruebas | Nuevo: `test_vistas_rechazo.py`. |
| Documentos | D-1022 a D-1026, CP-1911 a CP-1921, el recorrido CP-1921 en `Casos_recorrido_por_CU.md` y el cambio al TF (CU-104) en `Cambios_pendientes_documentacion3.md`. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_6.md](../pruebas/Pruebas_FRoja_Pedidos_6.md): 17 fallan.
- [Pruebas_FVerde_Pedidos_6.md](../pruebas/Pruebas_FVerde_Pedidos_6.md): la suite completa, 3737 pasan, ninguna falla, 3 omitidas; después, CP-1913 paso 4 (18 del rechazo pasan).
- [Pruebas_Mutacion_Pedidos_6.md](../pruebas/Pruebas_Mutacion_Pedidos_6.md): 26 de 26 detectados.

## 4. Problemas y cambios durante el trabajo

- **El correo al gerente** sale en el momento, sin tarea en segundo plano (respuesta 633): el gerente tiene que enterarse al rechazar; si falla, el rechazo queda hecho (634 a).
- **Una función de apoyo** para mostrar la ventana, que no estaba aprobada, se quitó antes de mostrar la implementación: el `render` quedó escrito en las dos vistas.
- **Mutación:** F03 sobrevivió en la primera corrida; se agregó CP-1913 paso 4 (respuesta 635).

## 5. En el servidor

`collectstatic`, por `pedidos.css`. Sin migración.

## 6. Pendiente

- Probar el rechazo en el navegador, con un producto que quede bajo el umbral (el correo al gerente).
- El siguiente paso del plan: los pedidos en &quot;Ver pendientes&quot; del proveedor.
