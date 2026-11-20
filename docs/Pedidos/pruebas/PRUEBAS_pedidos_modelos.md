# Pruebas — Modelo del módulo de Pedidos

| | |
|---|---|
| **Módulo** | Gestión de pedidos (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (respuestas 520 y 521): todo el modelo, `Pedido` e `ItemPedido`, con sus reglas (D-992 a D-994); recibir y rechazar un pedido (D-995 a D-997); y los puntos de contacto con inventario y proveedores, ya reales (D-998). Paso 3: realizar un pedido y el correo al proveedor (D-1008 a D-1010). Paso 8: realizar un pedido desde una consulta y su correo (D-1030, D-1031). Paso 10b: el pedido automático (CU-102, D-1040 a D-1042; el cierre de la consulta, en el documento del modelo de proveedores). Paso 11: las pruebas que simulaban pedidos y proveedores, en los documentos de inventario, proveedores y ventas (D-1043). Paso 12: el admin del módulo y la limpieza del inventario (D-1044 a D-1046). En inventario, la operación nueva para aumentar el stock de un empaquetado (D-1000, en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)). |
| **Código de pruebas** | `apps/pedidos/tests/test_models.py` y `apps/pedidos/tests/conftest.py`; CP-106 y D-1000 en `apps/inventario/tests/test_models.py`; CP-1852 en `apps/proveedores/tests/test_models.py` |
| **Documentos relacionados** | [Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md) (DEP-01); [PRUEBAS_proveedores_modelos.md](../../Proveedores/pruebas/PRUEBAS_proveedores_modelos.md) (las consultas y la baja del proveedor) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1834 y D-992 en adelante). "Estado" se completa después de implementar: los del paso 1, desde la fase verde 1 y la mutación 1 de pedidos.

---

## 1. Estrategia

- **Qué se prueba.** Los datos del pedido y sus combinaciones válidas (D-992, D-993), los productos del pedido (D-994), recibir (D-995) y rechazar (D-996), las operaciones simultáneas (D-997) y los puntos de contacto (D-998).
- **Cómo.** Pruebas del modelo sobre la base de prueba (D-999). Los pedidos se guardan directamente en la base: su creación, con el correo al proveedor, es del paso 3. Cada valor que el modelo rechaza también lo rechaza la base; las combinaciones se verifican por el dato en que se informan.
- **Datos.** Artículos de ferretería: los empaquetados MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (que vence); los proveedores Distribuidora Pérez S.R.L. y López Herramientas.
- **Operaciones simultáneas.** Con dos conexiones a la base: la segunda corre en otro hilo y se verifica que espere a la primera.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-992 | **El modelo del módulo** (paso 1; respuestas del autor 521, 522, 528, 530 y 532, 19/11/2026). Dos clases, con los nombres del modelo relacional salvo lo que se cambia. `Pedido`: `cod_pedido` (`PED-` y ocho dígitos, único; lo genera el sistema, así que el formato lo controlan el modelo y la base solo como protección, como en las consultas, las ventas y las reservas, y el caso lo verifica por el dato, sin un texto para el usuario: respuesta 540), `usuario` (quien lo hizo; vacío solo en el automático), `es_automatico` (nuevo, como `Consulta.es_automatica`), `proveedor`, `estado_pedido` (Pendiente, Recibido o Rechazado), `fecha_hora_creacion` y `fecha_hora_finalizacion` (en el modelo relacional `fecha_creacion` y `fecha_finalizacion`, de tipo fecha: se renombran y guardan también la hora, respuesta 530), `razon_rechazo`, `aclaracion_rechazo` (nuevo) y `consulta` (nuevo, opcional: la consulta de la que salió, `id_consulta` en el modelo relacional; a lo sumo un pedido por consulta, respuesta 532 a). `ItemPedido`: `pedido`, `producto` (un producto empaquetado), `cantidad` y `precio_total_compra`. Los id son la clave de Django; nada se borra (las relaciones protegen). Los cambios al modelo relacional, en la sección 5. |
| D-993 | **Las reglas del pedido** (respuestas del autor 523, 524 y 531, 19/11/2026). El modelo y la base controlan que un pedido Pendiente no tenga fecha de finalización ni razón; uno Recibido, fecha de finalización y no razón; uno Rechazado, fecha de finalización y razón; que la aclaración esté solo en uno Rechazado; y que el usuario quede vacío si y solo si es automático. La misma regla de la base que relaciona el estado con sus datos controla que el estado sea uno de los tres: no hay una regla aparte para el estado (mutación 1 de pedidos, B02 equivalente; respuesta 545). Las razones: &quot;El proveedor rechazó el pedido&quot;, &quot;Cancelamos el pedido&quot;, &quot;La mercancía estaba en mal estado&quot; y &quot;Otro&quot; (CU-104, RF-22). La aclaración, opcional, hasta 200 caracteres: &quot;La aclaración no puede superar los 200 caracteres.&quot;. Las combinaciones se verifican por el dato en que se informan, no por su texto, como en proveedores (D-779). |
| D-994 | **Los productos del pedido** (respuestas del autor 533 y 538, 19/11/2026). Solo productos empaquetados; la cantidad, un entero de 1 a 100.000 (&quot;La cantidad debe ser al menos 1.&quot;, &quot;La cantidad no puede superar 100.000.&quot;, como en las consultas); el precio total, mayor a 0, con hasta dos decimales y hasta 99.999.999,99 (&quot;El precio total debe ser mayor a 0.&quot;, &quot;El precio total admite hasta dos decimales.&quot;, &quot;El precio total no puede superar 99.999.999,99.&quot;). Un producto, una sola vez por pedido (CO-115). Que el pedido tenga al menos un producto lo controla la creación (paso 3). Al crear un pedido a mano no se ofrecen las filas del catálogo con precio 0 (respuesta 533; se prueba en el paso 3). |
| D-995 | **Recibir el pedido** (CU-103, CO-118; respuestas del autor 534 y 535, 19/11/2026). `pedido.recibir()`, con el pedido bloqueado y releído: solo uno Pendiente (si no, &quot;El pedido ya no está pendiente.&quot;); pasa a Recibido, con la fecha y hora de finalización, y suma la cantidad de cada producto a su stock con `aumentar_stock` (D-1000), que recalcula el estado del stock. Todo o nada: si falla la suma de un producto, no cambia nada. No hace falta controlar que un producto esté dado de baja: mientras el pedido está pendiente, sus productos no se pueden dar de baja (respuesta 541). Los lotes de los productos que vencen quedan por cargar: la ventana la abre la pantalla de la llegada (paso 6, respuesta 529). Devuelve el pedido. |
| D-996 | **Rechazar el pedido** (CU-104, CO-120; respuestas del autor 524 y 534, 19/11/2026). `pedido.rechazar(razon, aclaracion=&quot;&quot;)`, con el pedido bloqueado y releído: solo uno Pendiente (&quot;El pedido ya no está pendiente.&quot;); la razón es obligatoria y una de las cuatro (&quot;Seleccione la razón del rechazo.&quot;, CU-104 excepción 4); la aclaración, sin los espacios de los extremos. Pasa a Rechazado, con la fecha y hora, la razón y la aclaración; el stock no cambia. El aviso si un producto sigue bajo su umbral es del paso 7. Devuelve el pedido. Recibir y rechazar no reciben el usuario (la respuesta 534 los nombraba con él): el modelo relacional no guarda quién recibió o rechazó, y los anuncios los hace la pantalla. |
| D-997 | **Operaciones simultáneas** (respuesta del autor 534). Recibir y rechazar el mismo pedido a la vez: la segunda espera a la primera y se rechaza con &quot;El pedido ya no está pendiente.&quot;; el stock se suma una sola vez o ninguna. Se prueba en los dos órdenes (CP-1849; el segundo, agregado por la mutación 1 de pedidos, respuesta 543). |
| D-998 | **Los puntos de contacto, ya reales** (DEP-01; respuestas del autor 534, 536 y 539, 19/11/2026; modifica D-679 para DEP-01). `producto_en_pedido_pendiente(producto)` responde si el empaquetado está en algún pedido Pendiente; `pedidos_pendientes_del_proveedor(proveedor)`, los códigos de sus pedidos Pendiente, por código. Así, mientras un pedido esté pendiente, no se pueden dar de baja su proveedor ni sus productos. Se prueba desde los dos lados: los puntos de contacto, acá; las dos bajas, con un pedido real, en CP-106 (inventario, que deja de estar omitido) y CP-1852 (proveedores). Las demás pruebas que simulan pedidos se corrigen en el paso 9. `pedidos_pendientes_del_proveedor` pasa a devolver los pedidos, no sus códigos: D-1028, en el documento de pantallas de pedidos. |
| D-999 | **Cómo se prueba el paso 1** (respuesta del autor 537, 19/11/2026). Pruebas del modelo sobre la base de prueba, en `apps/pedidos/tests/test_models.py` (con `apps/pedidos/tests/conftest.py`; se borra el `apps/pedidos/tests.py` vacío). Los pedidos se guardan directamente en la base: su creación es del paso 3. Cada valor que el modelo rechaza también lo rechaza la base. Las operaciones simultáneas, con dos conexiones. |
| D-1008 | **Realizar un pedido** (CU-101 pasos 6 a 9, CO-115, CO-116; respuestas del autor 525, 526, 533, 565, 567, 570 y 577, 19/11/2026). `Pedido.realizar(usuario, proveedor, productos)`, donde `productos` son ternas de fila del catálogo, cantidad y precio mostrado. En una transacción, con el proveedor, las filas y sus productos bloqueados y releídos: el proveedor tiene que seguir activo (si no, &quot;El proveedor no existe.&quot;); tiene que haber al menos un producto (&quot;Debe ingresar la cantidad de al menos un producto.&quot;); cada fila tiene que ser del catálogo de ese proveedor, estar vinculada a un empaquetado activo, tener un precio mayor a 0 y el mismo precio que se mostró (si no, &quot;El catálogo del proveedor cambió: revise el pedido.&quot;; el precio mostrado solo se compara: el del pedido sale del catálogo); y cada cantidad, las reglas de D-994. Registra el pedido Pendiente, manual, del usuario, con el siguiente código (`PED-` y el más alto más uno), la fecha y hora y cada producto con su precio total (precio del catálogo por cantidad). Antes de terminar la transacción manda el correo al proveedor (D-1009): si no sale, deshace todo (no queda el pedido) y avisa la falla. Devuelve el pedido. El anuncio lo hace la pantalla. |
| D-1009 | **El correo al proveedor** (CU-101 paso 8, RF-23; respuesta del autor 568, 19/11/2026). Asunto &quot;Pedido de mercancía PED-00000001&quot;. Cuerpo: &quot;Hola Distribuidora Pérez S.R.L.:&quot;, &quot;Gama le realiza el siguiente pedido:&quot;, una línea por producto con los datos del catálogo del proveedor (&quot;LT-01 Martillo carpintero: 20 unidades a $ 9.500,00 = $ 190.000,00&quot;), &quot;Total: $ 214.000,00&quot; y la firma &quot;-Gama&quot;. Texto plano, a la dirección del proveedor. |
| D-1010 | **Cómo se prueba realizar** (respuesta del autor 570). En `apps/pedidos/tests/test_models.py`, sección 7: los correos quedan en memoria; la falla se simula con un servidor de correo que no responde para la dirección del proveedor, como en la consulta de disponibilidad. |
| D-1030 | **Realizar un pedido desde una consulta** (CU-34 secuencia alternativa 3, CU-101; respuestas del autor 525, 602, 603 b, 605, 647, 648, 650, 653 y 658 a, 20/11/2026). `Pedido.realizar_desde_consulta(usuario, respuesta, productos)`: `respuesta` es la respuesta del proveedor elegido en la consulta y `productos`, los agregados del catálogo, como ternas de fila, cantidad y precio mostrado (como D-1008). En una transacción, con la consulta, las filas y sus productos bloqueados y releídos: la consulta tiene que seguir Respondida (si no, &quot;Ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida.&quot;; también si ya salió un pedido de ella, porque queda Finalizada); la respuesta tiene que tener al menos un producto disponible (si no, &quot;Ese proveedor no tiene productos disponibles en esta consulta.&quot;). El proveedor y los productos de la consulta no se controlan: mientras la consulta está Respondida no se pueden dar de baja (respuesta 658 a). Los productos de la consulta son los que el proveedor marcó disponibles, con la cantidad consultada y el precio total que respondió; los no disponibles quedan afuera. Cada agregado, con las reglas de D-1008 (&quot;El catálogo del proveedor cambió: revise el pedido.&quot;) y las de la cantidad (D-994); si su producto ya es de la consulta, &quot;El producto ya está en la lista.&quot;. Registra el pedido Pendiente, manual, del usuario, con el siguiente código, vinculado a la consulta, con los productos de la consulta (precio respondido) y los agregados (precio del catálogo por cantidad); la consulta pasa a Finalizada. Antes de terminar la transacción manda el correo (D-1031): si no sale, deshace todo (no queda el pedido y la consulta sigue Respondida). Devuelve el pedido. El anuncio lo hace la pantalla. |
| D-1031 | **El correo del pedido desde una consulta** (respuestas del autor 606 y 651, 20/11/2026). Como D-1009 (asunto &quot;Pedido de mercancía PED-00000001&quot;, &quot;Hola Distribuidora Pérez S.R.L.:&quot;, &quot;Gama le realiza el siguiente pedido:&quot;, una línea por producto, &quot;Total: …&quot; y &quot;-Gama&quot;), con dos diferencias. Cada producto de la consulta vinculado a una fila del catálogo de ese proveedor (la que tiene su código del sistema) va con el código y el nombre de esa fila y el precio respondido (&quot;LT-01 Martillo carpintero: 20 unidades a $ 1.400,00 = $ 28.000,00&quot;); uno sin vincular, solo con el nombre del producto (&quot;Caja de clavos 2 pulgadas: 5 unidades a $ 1.300,00 = $ 6.500,00&quot;). El código del inventario no va nunca. Los agregados, como en D-1009. Primero los de la consulta, en su orden, y después los agregados. Antes de la firma, &quot;Según su respuesta a la consulta CON-00000001.&quot;. |
| D-1040 | **El pedido automático** (CU-102, CU-34 secuencia alternativa 2; respuestas del autor 668, 669, 670, 671, 673 a y 676, 20/11/2026; completa D-1030). Solo una consulta automática inicia un pedido automático: cuando se cierra con al menos una oferta, queda Respondida, como cualquiera, y al terminar de guardar el cierre pide la tarea `realizar_pedido_automatico(id_consulta)` (`apps/pedidos/tasks.py`, en segundo plano). La tarea pide a la mejor oferta (la primera del análisis, D-976) con `Pedido.realizar_desde_consulta` sin usuario: sin usuario, el pedido queda automático (`es_automatico`), con lo que ofreció ese proveedor al precio que respondió, vinculado a la consulta, que queda Finalizada; el correo es el de D-1031. Anuncia a todos &quot;Pedido de reposición automática&quot;: &quot;PED-00000001 a Distribuidora Pérez S.R.L.: Martillo carpintero (MAR001), 50 unidades (consulta CON-00000001)&quot;. Si el correo no sale, no queda el pedido, la consulta sigue Respondida (se puede pedir a mano desde el análisis, D-1032) y lo anuncia a todos como falla: &quot;No se pudo enviar el correo a Distribuidora Pérez S.R.L.: realice el pedido desde la consulta CON-00000001.&quot;. Si la consulta ya no está Respondida (un usuario pidió a mano en el instante entre el cierre y la tarea), la tarea no hace nada ni avisa (respuesta 673 a; sin caso de prueba, por decisión del autor). Una consulta manual no cambia: queda Respondida hasta que el usuario decida (CU-34). |
| D-1041 | **Sin ofertas** (CU-34 secuencia alternativa 1b, CU-35; respuestas del autor 668 y 677, 20/11/2026). Una consulta automática que se cierra sin ninguna oferta queda Finalizada, como hoy (D-976), y el cierre anuncia a todos &quot;Reposición automática&quot; como falla: &quot;La reposición automática de Martillo carpintero (MAR001) no se concretó: ningún proveedor lo tiene disponible. Realice otro pedido.&quot;. El correo de las respuestas listas (D-980) se manda igual, también con ofertas (respuesta 672 b). |
| D-1042 | **Cómo se prueba el paso 10b** (respuesta del autor 678). En `apps/pedidos/tests/test_models.py`, sección 9: el pedido sin usuario y la tarea, con el correo que falla. En `apps/proveedores/tests/test_models.py`, sección 26: el cierre de una automática con y sin ofertas, y el de una manual. Las tareas se ejecutan en el momento. El recorrido de CU-102 (flujo típico: los proveedores responden y el sistema pide a la mejor oferta) es CP-1954, en el documento de pantallas de pedidos y en `Casos_recorrido_por_CU.md`. |
| D-1043 | **Las pruebas que simulaban pedidos y proveedores** (respuestas del autor 680 b, 681 b, 682, 683, 684 a y 685, 20/11/2026; completa D-679, D-998 y D-1029). Pedidos y proveedores ya están hechos: las pruebas que los simulaban porque todavía no existían pasan a usarlos de verdad (los puntos de contacto `producto_en_pedido_pendiente` y `pedidos_pendientes_del_proveedor`, DEP-01; `producto_en_consulta_pendiente`, DEP-02; `iniciar_reposicion_automatica`, DEP-05). Las simulaciones de ventas, descuentos y clientes no cambian: aíslan a propósito lo que se prueba (respuesta 680). **Se eliminan** CP-1408, CP-1409 (modelo de proveedores), CP-1479, CP-1482 (pantallas de proveedores), CP-94 (modelo de inventario) y CP-1633 (pantallas de inventario), con sus pruebas (respuesta 681 b, mantenida en la 685; CP-1470 se deja, respuesta 686: el camino 4 de la caja blanca de la baja del producto y la concurrencia de la baja del proveedor quedan sin caso). **Sin simular, sin pendientes:** CP-1404, CP-1406, CP-1459, CP-1470, CP-1475, CP-1477, CP-1480, CP-1481 y las del catálogo (proveedores); CP-12, CP-22, CP-81 a CP-83, CP-90 a CP-93, CP-108, CP-109, CP-121, CP-1632, las de ventas y descuentos reales de las secciones 22 y 25, y las de la ventana de la baja, CP-272 a CP-280 (inventario), que conservan simuladas las reservas y los descuentos. **Con un pendiente real:** CP-88 (un pedido), CP-89 (una consulta), CP-277 pasos 1 y 2 y CP-279 (el pedido que aparece entre pedir la baja y confirmarla). Donde se verificaba a quién se le pregunta (CP-88, CP-89 y CP-92, D-51), un espía registra las llamadas sin cambiar lo que responden los módulos reales. **La reposición:** donde se verificaba que se iniciaba (CP-96, CP-226, CP-262, CP-525, CP-622, CP-716), un proveedor tiene el producto en su catálogo y se verifica la consulta automática real; donde se verificaba que no (CP-97, CP-98, CP-125, CP-219, CP-221, CP-224, CP-225, CP-231, CP-260, CP-267, CP-1631, CP-1700 y CP-622 paso 1), que no se anuncie &quot;Reposición automática&quot; (la reposición real siempre lo anuncia: respuesta 684 a); las que la simulaban solo para que no diera &quot;no implementado&quot; (ventas, descuentos, inventario) la usan real, y si el sistema hace algo más, se ajusta lo esperado (respuesta 682). Siguen simulando una falla, porque con el módulo real no se puede provocar: CP-93 (pasos 1 y 2), CP-99 y CP-227. No hay casos nuevos (respuesta 684). |
| D-1044 | **El admin de los pedidos** (respuestas del autor 687 a, 688 y 689, 20/11/2026; como el de las consultas y los catálogos, D-989). Herramienta de respaldo durante el desarrollo: los pedidos solo se consultan; no se agregan, modifican ni borran, y tampoco sus productos (confirmar la llegada y rechazar se hacen desde la pantalla: piden la carga de lotes, el aviso al gerente y los correos). La lista muestra el código, el proveedor, el estado, si es automático, el usuario y la fecha y hora de creación y de finalización, del más nuevo al más viejo; se filtra por el estado y por si es automático, y se busca por el código o por el nombre del proveedor. El detalle muestra todos sus datos de solo lectura (también la razón y la aclaración del rechazo y la consulta de la que salió) y, dentro, sus productos (producto, cantidad y precio total), de solo lectura. Nada de lo que se hace desde el admin se anuncia. Clases `PedidoAdmin` e `ItemPedidoInline`. |
| D-1045 | **Limpiar el inventario borra también los pedidos** (respuesta del autor 690 a, 20/11/2026; amplía D-990). `poblar_inventario --limpiar` fallaría con pedidos en la base (protegen a sus proveedores, consultas y productos): antes de lo de proveedores, borra los pedidos con sus productos, y el resumen de la consola los cuenta (&quot;Eliminados 1 pedidos, 1 proveedores, …&quot;). Con ventas o reservas sigue fallando sin borrar nada (respuesta 515). |
| D-1046 | **Cómo se prueba el admin** (respuesta del autor 691). Como el de proveedores (D-991): con una sesión del admin de un gerente se piden las páginas del admin (la lista con su búsqueda y sus filtros, el detalle) y se intenta agregar, modificar y borrar; se verifica lo que se muestra, que no cambie nada y que no se anuncie nada. En `apps/pedidos/tests/test_admin.py` (sección 10). La limpieza se prueba ejecutando el comando en la base de pruebas, con un pedido, en `apps/proveedores/tests/test_comandos.py`, junto a CP-1832 (sección 23 de proveedores). |

---

## 3. Casos de prueba

### 1. El pedido (D-992, D-993)

#### CP-1834 — Guardar un pedido manual y uno automático

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1834)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guardar un pedido manual y uno automático</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se guarden los datos de un pedido manual pendiente y los de uno automático.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-992, D-993</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar PED-00000001, manual, de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00.</td></tr><tr><td>2</td><td>Guardar PED-00000002, automático, sin usuario, a López, Pendiente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se guarda con esos datos, sin fecha de finalización, razón, aclaración ni consulta. Paso 2: se guarda sin usuario y como automático.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1835 — El código del pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1835)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El código del pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el formato del código y que no se repita, en el modelo y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-992; RF-22</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar los códigos PED-00000002, PED-1, PED-000000001, ped-00000002, CON-00000002 y &quot;PED-0000000a&quot;, y guardar los inválidos directamente en la base.</td></tr><tr><td>2</td><td>Guardar otro pedido con PED-00000001, validando y directamente en la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo PED-00000002 es válido; los demás se rechazan en el código, en el modelo y en la base (respuesta 540). Paso 2: se rechaza en el modelo y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1836 — Las combinaciones del estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1836)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las combinaciones del estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el modelo y la base rechacen las combinaciones del estado, las fechas, la razón y el usuario que no corresponden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-993</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar, validando y directamente en la base, cada pedido: Pendiente con fecha de finalización; Pendiente con razón; Recibido sin fecha de finalización; Recibido con razón; Rechazado sin fecha de finalización; Rechazado sin razón; Recibido con aclaración; manual sin usuario; automático con usuario; con el estado &quot;Cancelado&quot;; con la razón &quot;Llegó tarde&quot;.</td></tr><tr><td>2</td><td>Guardar un Recibido con fecha de finalización y un Rechazado con fecha, razón &quot;Otro&quot; y aclaración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: todos se rechazan en el modelo, cada uno en su dato, y en la base. Paso 2: se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1837 — La aclaración del rechazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1837)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La aclaración del rechazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el largo máximo de la aclaración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-993; RF-22</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar un Rechazado con una aclaración de 200 caracteres.</td></tr><tr><td>2</td><td>Con una de 201.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se guarda. Paso 2: &quot;La aclaración no puede superar los 200 caracteres.&quot;, en el modelo y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1838 — La consulta del pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1838)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta del pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta sea opcional y que tenga a lo sumo un pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-992; respuesta 532</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). La consulta CON-00000001, Respondida, a Pérez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar PED-00000001 a Pérez desde CON-00000001.</td></tr><tr><td>2</td><td>Guardar PED-00000002 sin consulta.</td></tr><tr><td>3</td><td>Guardar PED-00000003 desde CON-00000001, validando y directamente en la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se guardan. Paso 3: se rechaza en el modelo y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1839 — Nada se borra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1839)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nada se borra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se puedan borrar el usuario, el proveedor, la consulta ni los productos de un pedido, ni el pedido con sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-992</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00). El pedido salió de la consulta CON-00000001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar, directamente en la base, a la gerente, a Pérez, CON-00000001, MAR001 y PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Todos se rechazan: las relaciones lo protegen. No cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Los productos del pedido (D-994)

#### CP-1840 — La cantidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1840)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cantidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los límites de la cantidad, en el modelo y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-994; CU-101 paso 6</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar en PED-00000001 una línea de CLV001 con cantidad 1, y otra prueba con 100.000.</td></tr><tr><td>2</td><td>Con 0 y con 100.001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se guardan. Paso 2: &quot;La cantidad debe ser al menos 1.&quot; y &quot;La cantidad no puede superar 100.000.&quot;, en el modelo y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1841 — El precio total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1841)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El precio total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los límites del precio total, en el modelo y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-994; respuesta 538</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar una línea de CLV001 con precio total 0,01, y otra prueba con 99.999.999,99.</td></tr><tr><td>2</td><td>Con 0, con -1,00, con 12,345 y con 100.000.000,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se guardan. Paso 2: &quot;El precio total debe ser mayor a 0.&quot; (0 y -1,00), &quot;El precio total admite hasta dos decimales.&quot; y &quot;El precio total no puede superar 99.999.999,99.&quot;; la base rechaza los que son 0 o menos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1842 — Un producto una sola vez por pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1842)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto una sola vez por pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto no se repita en un pedido y que solo se pidan empaquetados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-994; CO-115</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar en PED-00000001 otra línea de MAR001, validando y directamente en la base.</td></tr><tr><td>2</td><td>Guardar una línea con el fraccionado MAR001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza en el modelo y en la base. Paso 2: se rechaza: el producto tiene que ser un empaquetado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Recibir (D-995)

#### CP-1843 — Recibir un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1843)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recibir un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que recibir pase el pedido a Recibido, sume el stock y recalcule su estado, y deje por cargar los lotes de lo que vence.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-103 pasos 4 y 5; CO-118; RF-22; D-995, D-1000</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Recibir PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001 queda Recibido, con la fecha y hora 20/11/2026 10:00 y sin razón. MAR001 queda con 25 (stock ideal) y PIN001 con 4 (de sin stock a stock bajo), con sus 4 unidades por cargar y sin lotes nuevos. CLV001 no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1844 — No se recibe un pedido que no está pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1844)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se recibe un pedido que no está pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se reciba un pedido recibido o rechazado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-117 precondición; D-995</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). PED-00000001 Recibido y PED-00000002 Rechazado, cada uno con 20 MAR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Recibir PED-00000001.</td></tr><tr><td>2</td><td>Recibir PED-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: &quot;El pedido ya no está pendiente.&quot;; no cambian ni el pedido ni el stock.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1845 — Recibir es todo o nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1845)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recibir es todo o nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla la suma del stock de un producto, no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-995, D-1000; respuesta 541</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Se simula una falla de la base al sumar el stock de PIN001.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Recibir PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Recibir falla; PED-00000001 sigue Pendiente, sin fecha de finalización, y MAR001 sigue con 5.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Rechazar (D-996)

#### CP-1846 — Rechazar un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1846)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Rechazar un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que rechazar pase el pedido a Rechazado con su razón y su aclaración, sin cambiar el stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 pasos 4 y 5; CO-120; RF-22; D-996</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Rechazar PED-00000001 con la razón &quot;La mercancía estaba en mal estado&quot; y la aclaración &quot;  Llegaron latas abolladas  &quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001 queda Rechazado, con la fecha y hora 20/11/2026 10:00, la razón y la aclaración &quot;Llegaron latas abolladas&quot;. El stock de MAR001 y PIN001 no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1847 — Los datos del rechazo que no se aceptan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1847)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos del rechazo que no se aceptan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la razón obligatoria y válida y el largo de la aclaración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 excepción 4; D-993, D-996</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Rechazar PED-00000001 sin razón.</td></tr><tr><td>2</td><td>Con la razón &quot;Llegó tarde&quot;.</td></tr><tr><td>3</td><td>Con la razón &quot;Otro&quot; y una aclaración de 201 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: &quot;Seleccione la razón del rechazo.&quot;. Paso 3: &quot;La aclaración no puede superar los 200 caracteres.&quot;. En todos, PED-00000001 sigue Pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1848 — No se rechaza un pedido que no está pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1848)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se rechaza un pedido que no está pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se rechace un pedido recibido o rechazado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-119 precondición; D-996</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). PED-00000001 Recibido y PED-00000002 Rechazado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Rechazar PED-00000001 y PED-00000002 con la razón &quot;Otro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: &quot;El pedido ya no está pendiente.&quot;; no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Operaciones simultáneas (D-997)

#### CP-1849 — Recibir y rechazar a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1849)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recibir y rechazar a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se recibe y se rechaza el mismo pedido al mismo tiempo, se haga solo una de las dos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-997; paso 2 agregado por la mutación 1 de pedidos, respuesta 543</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Recibir PED-00000001 y, al mismo tiempo, en otra conexión, rechazarlo con la razón &quot;Otro&quot;.</td></tr><tr><td>2</td><td>En otra situación inicial, igual, rechazar PED-00000001 con la razón &quot;Otro&quot; y, al mismo tiempo, en otra conexión, recibirlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el rechazo espera al recibo y se rechaza con &quot;El pedido ya no está pendiente.&quot;; PED-00000001 queda Recibido y MAR001 con 25. Paso 2: el recibo espera al rechazo y se rechaza con &quot;El pedido ya no está pendiente.&quot;; PED-00000001 queda Rechazado y MAR001 sigue con 5.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. Los puntos de contacto (D-998)

#### CP-1850 — El producto en un pedido pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1850)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El producto en un pedido pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el punto de contacto responda según los pedidos pendientes reales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-01; CU-03 paso 4; D-998</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). El pedido manual PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar por MAR001, PIN001 y CLV001.</td></tr><tr><td>2</td><td>Recibir PED-00000001 y preguntar por MAR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: MAR001 y PIN001, sí; CLV001, no. Paso 2: no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1851 — Los pedidos pendientes del proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1851)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los pedidos pendientes del proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el punto de contacto devuelva los pedidos pendientes del proveedor, por código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-998, D-1028; CU-30, CU-37</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 20: stock bajo) y CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10), que no vencen, y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5), que vence; MAR001 tiene un fraccionado, MAR001F. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). De Pérez: PED-00000003 y PED-00000001 Pendientes y PED-00000002 Rechazado. De López, PED-00000004 Pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar por Pérez y por López.</td></tr><tr><td>2</td><td>Recibir PED-00000003 y preguntar por Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: de Pérez, los pedidos PED-00000001 y PED-00000003, en ese orden; de López, PED-00000004. Paso 2: de Pérez, PED-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Realizar un pedido (D-1008 a D-1010)

#### CP-1871 — Realizar un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1871)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Realizar un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se registre el pedido con sus productos y que salga el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 pasos 7 y 8; CO-116; RF-22, RF-23; D-1008, D-1009</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>La gerente realiza un pedido a Pérez con LT-01 (20, mostrado 9500,00) y LT-02 (20, mostrado 1200,00).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda PED-00000001, Pendiente, manual, de la gerente, a Pérez, creado el 20/11/2026 a las 10:00, con MAR001 (20, 190.000,00) y CLV001 (20, 24.000,00). Sale un correo a ventas@perez.com.ar con el asunto &quot;Pedido de mercancía PED-00000001&quot;, &quot;Hola Distribuidora Pérez S.R.L.:&quot;, &quot;Gama le realiza el siguiente pedido:&quot;, &quot;LT-01 Martillo carpintero: 20 unidades a $ 9.500,00 = $ 190.000,00&quot;, &quot;LT-02 Caja de clavos 2 pulgadas: 20 unidades a $ 1.200,00 = $ 24.000,00&quot;, &quot;Total: $ 214.000,00&quot; y &quot;-Gama&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1872 — El código sigue al más alto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1872)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El código sigue al más alto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código sea el siguiente al más alto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-22; D-1008</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez. Ya existen PED-00000001 y PED-00000003.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>La gerente realiza un pedido a Pérez con LT-01 (5, mostrado 9500,00).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda PED-00000004.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1873 — Lo que no se registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1873)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si un dato no corresponde, no se registre nada ni salga ningún correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 excepciones 4 y 6; D-1008; respuestas 525, 533 y 577</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Realizar un pedido a Ferretera Gómez (dada de baja).</td></tr><tr><td>2</td><td>A Pérez, sin productos.</td></tr><tr><td>3</td><td>A Pérez, con LH-9 (de López).</td></tr><tr><td>4</td><td>A Pérez, con LT-04 (sin vincular).</td></tr><tr><td>5</td><td>A Pérez, con LT-05 (producto dado de baja).</td></tr><tr><td>6</td><td>A Pérez, con LT-03 (precio 0).</td></tr><tr><td>7</td><td>A Pérez, con LT-01 y el precio mostrado 9000,00.</td></tr><tr><td>8</td><td>A Pérez, con LT-01 y la cantidad 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El proveedor no existe.&quot;. Paso 2: &quot;Debe ingresar la cantidad de al menos un producto.&quot;. Pasos 3 a 7: &quot;El catálogo del proveedor cambió: revise el pedido.&quot;. Paso 8: &quot;La cantidad debe ser al menos 1.&quot;. En todos, no queda ningún pedido ni sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1874 — Si el correo falla, no queda nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1874)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el correo falla, no queda nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el correo no sale, no quede el pedido y el código no se gaste.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 excepción 8; D-1008; respuesta 526</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el servidor de correo sin responder para ventas@perez.com.ar, la gerente realiza un pedido a Pérez con LT-01 (20, mostrado 9500,00).</td></tr><tr><td>2</td><td>Con el servidor ya respondiendo, lo vuelve a realizar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: falla; no queda ningún pedido ni producto del pedido. Paso 2: queda PED-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1892 — Las filas que se pueden pedir

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1892)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las filas que se pueden pedir</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica qué filas de los catálogos se pueden pedir: de un proveedor activo, vinculadas a un empaquetado activo y con precio mayor a 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1008, D-1011, D-1012; respuesta 581</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir las filas que se pueden pedir.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LT-01, LT-02 y LH-9. No LT-03 (precio 0), LT-04 (sin vincular), LT-05 (producto dado de baja), la de Sosa Herramientas (sin vincular) ni la de Ferretera Gómez (proveedor dado de baja).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Realizar un pedido desde una consulta (D-1030, D-1031)

#### CP-1923 — Realizar un pedido desde la consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1923)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Realizar un pedido desde la consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el pedido lleve los productos que el proveedor ofreció, con su precio, que la consulta quede finalizada y vinculada, y el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 secuencia alternativa 3; CU-101; D-1030, D-1031</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>La gerente realiza el pedido desde la respuesta de Pérez a CON-00000001, sin agregados.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001, Pendiente, manual, de la gerente, a Pérez, vinculado a CON-00000001, con 20 MAR001 (28.000,00) y 3 PIN001 (6.000,00), sin CLV001. CON-00000001 queda Finalizada. Un correo a ventas@perez.com.ar, &quot;Pedido de mercancía PED-00000001&quot;: &quot;Hola Distribuidora Pérez S.R.L.:&quot;, &quot;Gama le realiza el siguiente pedido:&quot;, &quot;LT-01 Martillo carpintero: 20 unidades a $ 1.400,00 = $ 28.000,00&quot;, &quot;LT-03 Pintura látex: 3 unidades a $ 2.000,00 = $ 6.000,00&quot;, &quot;Total: $ 34.000,00&quot;, &quot;Según su respuesta a la consulta CON-00000001.&quot; y &quot;-Gama&quot;; no aparecen MAR001 ni PIN001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1924 — Productos vinculados y sin vincular al catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1924)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Productos vinculados y sin vincular al catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las líneas del correo de un producto que está en el catálogo del proveedor y de uno que no.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1030, D-1031</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>La gerente realiza el pedido desde la respuesta de López a CON-00000001, sin agregados.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001 a López, con 20 MAR001 (30.000,00) y 5 CLV001 (6.500,00). El correo, a contacto@lopez.com: &quot;LH-9 Martillo carpintero: 20 unidades a $ 1.500,00 = $ 30.000,00&quot;, &quot;Caja de clavos 2 pulgadas: 5 unidades a $ 1.300,00 = $ 6.500,00&quot; y &quot;Total: $ 36.500,00&quot;; no aparecen MAR001 ni CLV001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1925 — Con productos agregados del catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1925)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con productos agregados del catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los agregados entren con el precio del catálogo, después de los de la consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1030, D-1031</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>La gerente realiza el pedido desde la respuesta de Pérez, con LT-02 (10 unidades, precio mostrado 1200,00).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001 con 20 MAR001 (28.000,00), 3 PIN001 (6.000,00) y 10 CLV001 (12.000,00). En el correo, después de las dos líneas de la consulta, &quot;LT-02 Caja de clavos 2 pulgadas: 10 unidades a $ 1.200,00 = $ 12.000,00&quot;, y &quot;Total: $ 46.000,00&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1926 — Lo que no se puede agregar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1926)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se puede agregar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se registre el pedido con un agregado que no corresponde.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1008, D-1030</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Realizar el pedido desde la respuesta de Pérez con LT-01 (1 unidad, 9500,00), que es de un producto de la consulta.</td></tr><tr><td>2</td><td>Con LH-9 (1 unidad, 9800,00), que es del catálogo de López.</td></tr><tr><td>3</td><td>Con LT-02 (1 unidad) y el precio mostrado 1100,00.</td></tr><tr><td>4</td><td>Con LT-04 (1 unidad, 300,00), sin vincular.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El producto ya está en la lista.&quot;. Pasos 2 a 4: &quot;El catálogo del proveedor cambió: revise el pedido.&quot;. En cada paso no se registra ningún pedido, CON-00000001 sigue Respondida y no sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1927 — La consulta ya no está respondida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1927)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta ya no está respondida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que de una consulta salga un solo pedido y que de una finalizada no salga ninguno.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1030; respuesta del autor 605</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Realizar el pedido desde la respuesta de Pérez a CON-00000001.</td></tr><tr><td>2</td><td>Realizar el pedido desde la respuesta de López a CON-00000001.</td></tr><tr><td>3</td><td>Realizar el pedido desde la respuesta de Pérez a CON-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000001. Pasos 2 y 3: &quot;Ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida.&quot;; no se registra otro pedido y sale un solo correo (el del paso 1).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1928 — Una respuesta sin oferta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1928)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una respuesta sin oferta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pida a un proveedor que no ofreció nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1030; respuesta del autor 659</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Realizar el pedido desde la respuesta de Sosa Herramientas a CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Ese proveedor no tiene productos disponibles en esta consulta.&quot;. No se registra ningún pedido, CON-00000001 sigue Respondida y no sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1929 — El correo no sale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1929)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo no sale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el correo falla, no quede el pedido y la consulta siga respondida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos, proveedores e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 excepción 8; D-1030</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Los correos quedan en memoria; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el servidor de correo sin responder para ventas@perez.com.ar, realizar el pedido desde la respuesta de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa la falla. No queda ningún pedido ni producto de pedido, y CON-00000001 sigue Respondida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. El pedido automático (D-1040 a D-1042)

#### CP-1948 — El pedido sin usuario es automático

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1948)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido sin usuario es automático</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que realizar un pedido desde una consulta sin usuario lo registre como automático.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos y proveedores, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-102 pasos 2 a 4; D-1030, D-1040</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, el empaquetado activo MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 50). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), con LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00) en su catálogo; López Herramientas (contacto@lopez.com), con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). La gerente Gabriela Gómez (gerente@gama.com), activa. CON-00000001, automática, Respondida, a Pérez y López, con 50 MAR001: Pérez respondió 1400,00 (70.000,00) y López 1500,00 (75.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Realizar el pedido desde la respuesta de Pérez a CON-00000001, sin usuario y sin agregados.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001, Pendiente, automático, sin usuario, a Pérez, vinculado a CON-00000001, con 50 MAR001 (70.000,00). CON-00000001 queda Finalizada. El correo a ventas@perez.com.ar, &quot;Pedido de mercancía PED-00000001&quot;, con &quot;LT-01 Martillo carpintero: 50 unidades a $ 1.400,00 = $ 70.000,00&quot;, &quot;Total: $ 70.000,00&quot; y &quot;Según su respuesta a la consulta CON-00000001.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1949 — La tarea pide a la mejor oferta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1949)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea pide a la mejor oferta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea del pedido automático le pida a la mejor oferta y lo anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos y proveedores, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 secuencia alternativa 2; CU-102; D-1040</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, el empaquetado activo MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 50). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), con LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00) en su catálogo; López Herramientas (contacto@lopez.com), con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). La gerente Gabriela Gómez (gerente@gama.com), activa. CON-00000001, automática, Respondida, a Pérez y López, con 50 MAR001: Pérez respondió 1400,00 (70.000,00) y López 1500,00 (75.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea del pedido automático de CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001, automático, a Pérez (la mejor oferta: 70.000,00), con 50 MAR001; CON-00000001 Finalizada; un solo correo de pedido, a Pérez. Se anunció &quot;Pedido de reposición automática&quot;: &quot;PED-00000001 a Distribuidora Pérez S.R.L.: Martillo carpintero (MAR001), 50 unidades (consulta CON-00000001)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1950 — El correo del pedido automático no sale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1950)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo del pedido automático no sale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el correo falla, no quede el pedido, la consulta siga respondida y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de pedidos y proveedores, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-102 excepción 4; D-1040</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento; se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, el empaquetado activo MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 50). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), con LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00) en su catálogo; López Herramientas (contacto@lopez.com), con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). La gerente Gabriela Gómez (gerente@gama.com), activa. CON-00000001, automática, Respondida, a Pérez y López, con 50 MAR001: Pérez respondió 1400,00 (70.000,00) y López 1500,00 (75.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el servidor de correo sin responder para ventas@perez.com.ar, ejecutar la tarea del pedido automático de CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No hay pedidos; CON-00000001 sigue Respondida. Se anunció &quot;Pedido de reposición automática&quot; como falla: &quot;No se pudo enviar el correo a Distribuidora Pérez S.R.L.: realice el pedido desde la consulta CON-00000001.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. El admin y la limpieza del inventario (D-1044 a D-1046)

#### CP-1955 — Lo que no se hace desde el admin de pedidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1955)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se hace desde el admin de pedidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que desde el admin no se agreguen, modifiquen ni borren pedidos ni sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1044, D-1046</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Distribuidora Pérez S.R.L. y López Herramientas, activos. La gerente Gabriela Gómez (gerente@gama.com). PED-00000001, de la gerente a Pérez, Pendiente, creado el 18/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 5 CLV001 (6.000,00); PED-00000002, automático, a López, Recibido, creado el 19/11/2026 a las 09:00 y recibido a las 15:00, con 20 MAR001 (196.000,00), vinculado a la consulta automática CON-00000001; PED-00000003, de la gerente a Pérez, Rechazado, creado el 19/11/2026 a las 10:00 y rechazado a las 15:00, razón &quot;El proveedor rechazó el pedido&quot;, aclaración &quot;Sin stock en el proveedor&quot;, con 5 CLV001 (6.000,00).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar agregar un pedido.</td></tr><tr><td>2</td><td>Intentar guardar PED-00000001 con otro estado, y borrarlo (también con la acción &quot;Eliminar&quot;).</td></tr><tr><td>3</td><td>Abrir PED-00000001 y buscar cómo agregar, modificar o borrar uno de sus productos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: el admin no lo permite (no hay botón para agregar ni para borrar, la acción de borrar no está y pedir las páginas responde que no tiene permiso); PED-00000001 sigue Pendiente, con sus dos productos. Paso 3: los productos se ven, sin campos para editar ni para borrar, y sin la fila para agregar. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1956 — La lista de los pedidos en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1956)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista de los pedidos en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las columnas, el orden, la búsqueda y los filtros de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1044, D-1046</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Distribuidora Pérez S.R.L. y López Herramientas, activos. La gerente Gabriela Gómez (gerente@gama.com). PED-00000001, de la gerente a Pérez, Pendiente, creado el 18/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 5 CLV001 (6.000,00); PED-00000002, automático, a López, Recibido, creado el 19/11/2026 a las 09:00 y recibido a las 15:00, con 20 MAR001 (196.000,00), vinculado a la consulta automática CON-00000001; PED-00000003, de la gerente a Pérez, Rechazado, creado el 19/11/2026 a las 10:00 y rechazado a las 15:00, razón &quot;El proveedor rechazó el pedido&quot;, aclaración &quot;Sin stock en el proveedor&quot;, con 5 CLV001 (6.000,00).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista de los pedidos.</td></tr><tr><td>2</td><td>Buscar &quot;00000002&quot; y &quot;pérez&quot;.</td></tr><tr><td>3</td><td>Filtrar por Rechazado y, después, por los automáticos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las columnas código, proveedor, estado, si es automático, usuario, fecha y hora de creación y de finalización; las filas PED-00000003, PED-00000002 y PED-00000001, en ese orden. Paso 2: &quot;00000002&quot; encuentra solo PED-00000002; &quot;pérez&quot;, PED-00000003 y PED-00000001. Paso 3: el costado de la lista ofrece los dos filtros, por estado y por automático, con sus opciones; Rechazado, solo PED-00000003; automáticos, solo PED-00000002 (el costado, agregado por la mutación 11, respuesta 692).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1957 — El detalle de un pedido en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1957)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El detalle de un pedido en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el detalle muestre todos los datos del pedido y sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin de Django, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1044, D-1046</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Distribuidora Pérez S.R.L. y López Herramientas, activos. La gerente Gabriela Gómez (gerente@gama.com). PED-00000001, de la gerente a Pérez, Pendiente, creado el 18/11/2026 a las 09:00, con 20 MAR001 (190.000,00) y 5 CLV001 (6.000,00); PED-00000002, automático, a López, Recibido, creado el 19/11/2026 a las 09:00 y recibido a las 15:00, con 20 MAR001 (196.000,00), vinculado a la consulta automática CON-00000001; PED-00000003, de la gerente a Pérez, Rechazado, creado el 19/11/2026 a las 10:00 y rechazado a las 15:00, razón &quot;El proveedor rechazó el pedido&quot;, aclaración &quot;Sin stock en el proveedor&quot;, con 5 CLV001 (6.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir PED-00000003.</td></tr><tr><td>2</td><td>Abrir PED-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000003, Distribuidora Pérez S.R.L., la gerente, Rechazado, la razón &quot;El proveedor rechazó el pedido&quot; y la aclaración &quot;Sin stock en el proveedor&quot;, y su producto, 5 CLV001 con 6.000,00. Paso 2: PED-00000002, automático, sin usuario, Recibido, con la consulta CON-00000001, y su producto, 20 MAR001 con 196.000,00. Todos los datos, de solo lectura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1958 — Limpiar el inventario borra también los pedidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1958)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Limpiar el inventario borra también los pedidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la limpieza del inventario no falle con pedidos en la base y los cuente en el resumen.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando, base de datos de pruebas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-990, D-1045, D-1046</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos subidos se guardan en una carpeta temporal de la prueba. La base es la de pruebas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El inventario cargado con poblar_inventario --cantidad 150. Distribuidora Pérez S.R.L., con la consulta CON-00000001, Respondida, a Pérez, con un producto del inventario, y el pedido PED-00000001, Pendiente, a Pérez, vinculado a CON-00000001, con ese producto.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_inventario --limpiar --cantidad 150.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No quedan pedidos, productos de pedidos, proveedores, consultas ni productos consultados. El resumen dice &quot;Eliminados 1 pedidos, 1 proveedores, …&quot;. El inventario se vuelve a cargar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| Modelo relacional (`Pedido`, `ItemPedido`), RF-22 (D-992 a D-994) | CP-1834 a CP-1842 |
| CU-103 (confirmar llegada), CO-117, CO-118 (D-995, D-1000) | CP-1843 a CP-1845; en inventario, CP-1853 y CP-1854 |
| CU-104 (confirmar rechazo), CO-119, CO-120 (D-996) | CP-1846 a CP-1848 |
| Operaciones simultáneas (D-997) | CP-1849 |
| CU-101 (crear pedido), CO-116, RF-22, RF-23: realizar y el correo (D-1008, D-1009) | CP-1871 a CP-1874, CP-1892 |
| CU-34 secuencia alternativa 3, CU-101, RF-23: realizar desde una consulta y el correo (D-1030, D-1031) | CP-1923 a CP-1929 |
| CU-102 (pedido automático), CU-34 secuencias alternativas 1b y 2, RF-22, RF-23 (D-1040 a D-1042) | CP-1948 a CP-1950; el cierre, CP-1951 a CP-1953 (proveedores); el recorrido, CP-1954 (pantallas) |
| El admin del módulo (D-1044, D-1046) | CP-1955 a CP-1957 |
| La limpieza del inventario (D-990, D-1045) | CP-1958 |
| DEP-01, CU-03 paso 4 y CU-30: los puntos de contacto y las bajas (D-998) | CP-1850, CP-1851; en inventario, CP-106; en proveedores, CP-1852 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (secciones 1.1 y 1.11).

| Dónde | Cambio | Decisión |
|---|---|---|
| Modelo relacional (`Pedido`) | `fecha_creacion` y `fecha_finalizacion` pasan a `fecha_hora_creacion` y `fecha_hora_finalizacion`, con fecha y hora; `fecha_hora_finalizacion` y `razon_rechazo` no son obligatorias (vacías mientras el pedido está pendiente; la razón, solo en uno rechazado). | D-992, D-993 |
| Modelo relacional (`Pedido`) | `id_usuario` puede quedar vacío, solo en el pedido automático (CU-102); se agregan `es_automatico` (bool, not null), `aclaracion_rechazo` (varchar2(200), opcional, solo en uno rechazado) e `id_consulta` (referencia opcional y única a `Consulta`: la consulta de la que salió el pedido). | D-992, D-993 |
| Modelo relacional (enum `razon_rechazo`) | Los valores pasan a ser los de CU-104 y RF-22: &quot;El proveedor rechazó el pedido&quot;, &quot;Cancelamos el pedido&quot;, &quot;La mercancía estaba en mal estado&quot; y &quot;Otro&quot;. | D-993 |
| Modelo relacional (`ItemPedido`) | `cantidad`, de 1 a 100.000; `precio_total_compra`, mayor a 0. | D-994 |
| CO-118 y CO-120 (postcondiciones) | Se registra la fecha y hora de finalización (CU-103 paso 4 y CU-104 paso 5 ya lo dicen). | D-995, D-996 |
| CU-102 (pasos 1 a 5 y excepción 4) y CU-34 (secuencia alternativa 2) | Solo una consulta automática inicia el pedido automático, al cerrarse con ofertas, en segundo plano: a la mejor oferta, con lo que ofreció y al precio que respondió, sin usuario; el correo usa los códigos del catálogo del proveedor y cita la consulta. Si el correo falla, la consulta queda respondida para pedir a mano desde el análisis. | D-1040 |
| CU-34 (secuencia alternativa 1b) y CU-35 | Una consulta automática sin ofertas queda finalizada y se avisa a todos que la reposición no se concretó. | D-1041 |
