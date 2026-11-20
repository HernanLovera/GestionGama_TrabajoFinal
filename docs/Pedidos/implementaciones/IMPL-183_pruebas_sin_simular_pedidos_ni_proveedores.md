# IMPL-183: las pruebas que simulaban pedidos y proveedores

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Pruebas de inventario, proveedores, ventas y descuentos (paso del plan de pedidos: corregir las pruebas que simulan pedidos) |
| **Tipo de cambio** | Corrección de pruebas, sin cambios en el código del sistema: decisiones, pruebas, verificación con la suite completa y mutación de los puntos de contacto |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 680 a 686, los documentos y las pruebas |
| **Decisiones** | D-1043 ([PRUEBAS_pedidos_modelos.md](../pruebas/PRUEBAS_pedidos_modelos.md)) |
| **Pruebas** | Las de D-1043, en `apps/inventario/tests`, `apps/proveedores/tests`, `apps/ventas/tests` y `apps/descuentos/tests` (30 archivos) |
| **Documentación** | DEP-01, DEP-02, DEP-05; los casos de D-1043 en los documentos de inventario, proveedores y ventas |

---

## 1. Qué se resolvió

- **Pedidos y proveedores ya no se simulan** en las pruebas de los otros módulos: los puntos de contacto `producto_en_pedido_pendiente`, `pedidos_pendientes_del_proveedor`, `producto_en_consulta_pendiente` e `iniciar_reposicion_automatica` responden de verdad. Las simulaciones de ventas, descuentos y clientes no cambiaron: aíslan a propósito lo que se prueba (respuesta 680).
- **Los casos que daban por hecho que no había nada pendiente** dejaron de simularlo; **los que necesitaban un pendiente** (CP-88, CP-89, CP-277 y CP-279) tienen un pedido o una consulta reales; **la reposición** se verifica con la consulta automática real (CP-96, CP-226, CP-262, CP-525, CP-622, CP-716) o con que no se anuncie (684 a).
- **Se eliminaron** CP-1408, CP-1409, CP-1479, CP-1482, CP-94 y CP-1633 (respuestas 681 b y 685); CP-1470 se dejó (686).
- **Siguen simulando una falla**, porque con los módulos reales no se puede provocar: CP-93 (pasos 1 y 2), CP-99 y CP-227.
- **Un espía** registra a quién le pregunta la baja del producto, sin cambiar lo que responden pedidos y consultas (CP-88, CP-89 y CP-92, D-51).

## 2. Registros

- Sin fase roja: no hay implementación (las pruebas corregidas pasan con el código que ya existía).
- [Pruebas_FVerde_Pedidos_10.md](../pruebas/Pruebas_FVerde_Pedidos_10.md): la suite completa, 3792 pasan, ninguna falla, 1 omitida (CP-281).
- [Pruebas_Mutacion_Pedidos_10.md](../pruebas/Pruebas_Mutacion_Pedidos_10.md): 6 de 6 detectados (los cambios en los puntos de contacto reales ahora hacen fallar las pruebas).

## 3. Problemas y cambios durante el trabajo

- **CP-1470** prueba también la modificación de un proveedor inexistente o dado de baja (la descripción que se dio al autor decía solo la baja); se le volvió a consultar y se dejó (686).
- **CP-279** también simulaba un pedido pendiente y no estaba en la lista inicial; se le puso un pedido real.
- **CP-93** provoca fallas en pedidos y consultas: se mantuvo como simulación de falla.
- **Un script de los cambios** se corrió con una versión anterior por un error al editarlo con un heredoc; se restauraron los archivos de la copia y se repitió.
- **La primera corrida de la mutación** se descartó: quedaron dos corriendo a la vez sobre la misma copia.

## 4. Pendiente

- El siguiente paso del plan: el admin del módulo de pedidos.
