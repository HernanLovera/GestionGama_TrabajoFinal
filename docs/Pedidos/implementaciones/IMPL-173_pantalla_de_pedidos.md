# IMPL-173: la pantalla de pedidos (paso 2)

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de pedidos (pantalla); roles (los permisos del módulo); usuarios (la pantalla de inicio y el menú) |
| **Tipo de cambio** | Paso 2 del plan del módulo: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/11/2026): la imagen de la pantalla y las respuestas 547 a 559, los documentos, las pruebas, la implementación (con CP-1313 adaptado) y la migración con respaldo |
| **Decisiones** | D-1001 a D-1005 ([PRUEBAS_pedidos_pantallas.md](../pruebas/PRUEBAS_pedidos_pantallas.md)); cambia D-586 (usuarios) |
| **Pruebas** | CP-1855 a CP-1867 (`apps/pedidos/tests/test_vistas_pedidos.py`); CP-1868 (roles); adaptados CP-1032, CP-1033, CP-1055, CP-1061, CP-1067, CP-1124, CP-1193 y CP-1313 (roles) y CP-1126, CP-1146, CP-1148 y CP-1149 (usuarios) |
| **Documentación** | CU-106 a CU-108, RF-20, RF-24 |

---

## 1. Qué se resolvió

- **La pantalla de pedidos** (`/pedidos/`), como en la imagen del autor: el encabezado con el total; arriba, la búsqueda, la fecha (&quot;Fecha creación/finalización&quot;), &quot;Limpiar filtros&quot; y &quot;Crear pedido&quot;; debajo, el filtro de estado con botones de opción (&quot;Todos&quot;, &quot;Pendientes&quot;, &quot;Recibidos&quot;, &quot;Rechazados&quot;), como en ventas; la tabla con el código, las fechas (solo el día), el proveedor, la etiqueta del estado, &quot;Ver&quot; y, en los pendientes, &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot;. Del más nuevo al más viejo, 15 por página.
- **La búsqueda y los filtros** se combinan y quedan en la dirección; la fecha encuentra los pedidos creados o finalizados ese día (CU-107); un valor inválido no restringe.
- **Los botones de los pasos siguientes** se ven según sus permisos y funcionan en sus pasos (3, 4, 6 y 7).
- **Los tres permisos** (`pedidos.ver_pedidos`, `pedidos.realizar_pedido`, `pedidos.confirmar_pedido`), para Gerente y Empleado: 40 permisos en total, 35 del Empleado, y el módulo Pedidos en la ventana de roles.
- **El menú y la pantalla de inicio:** el botón &quot;Pedidos&quot; lleva a la pantalla y aparece solo con el permiso; después de iniciar sesión se va a la primera pantalla en el orden del menú, ahora con pedidos y proveedores (proveedores faltaba). CP-1148 y CP-1149 dejaron de estar omitidos.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/forms.py` | Nuevo: `FiltroPedidosForm`. |
| `apps/pedidos/views/__init__.py`, `apps/pedidos/views/pedidos.py` | Nuevos: la vista `pedidos`. Se borró `apps/pedidos/views.py`, vacío. |
| `apps/pedidos/urls.py`, `config/urls.py` | La dirección `/pedidos/`. |
| `apps/pedidos/templates/pedidos/pedidos.html`, `partials/_tabla_pedidos.html` | Nuevas: la pantalla y su tabla, con el script de &quot;Limpiar filtros&quot; como en ventas. |
| `static/css/pedidos.css` | Nuevo: los colores de los estados, los botones de un pedido pendiente y la barra. |
| `apps/roles/migrations/0009_permisos_de_pedidos.py` | Nueva: los tres permisos para Gerente y Empleado. |
| `templates/partials/sidebar.html` | El botón &quot;Pedidos&quot;, con su permiso y su dirección. |
| `apps/usuarios/servicios.py` | `primera_pantalla` con pedidos y proveedores. |
| Pruebas | Nueva: `apps/pedidos/tests/test_vistas_pedidos.py`; adaptadas en roles y usuarios. |
| Documentos | `PRUEBAS_pedidos_pantallas.md` (nuevo), los casos de roles y usuarios y los cambios al TF (1.11). |

## 3. Registros

- [Pruebas_FRoja_Pedidos_2.md](../pruebas/Pruebas_FRoja_Pedidos_2.md): 42 fallan y 111 pasan.
- [Pruebas_FVerde_Pedidos_2.md](../pruebas/Pruebas_FVerde_Pedidos_2.md): la suite completa, 3612 pasan, ninguna falla, 4 omitidas.
- [Pruebas_Mutacion_Pedidos_2.md](../pruebas/Pruebas_Mutacion_Pedidos_2.md): 28 de 28 detectados.

## 4. Problemas y cambios durante el trabajo

- **CP-1313** (la casilla de cada módulo en la ventana de roles) contaba 5 módulos y no estaba entre los casos previstos en D-1004: apareció al correr las pruebas en la copia y se adaptó a 6, con Pedidos, aprobado por el autor junto con la implementación.
- **El filtro de estado** se propuso primero como un desplegable; el autor pidió botones de opción, como en inventario y en ventas (respuesta 558), y &quot;Limpiar filtros&quot; (559).
- **El filtro de estados de otras pantallas** (consultas y usuarios dicen &quot;Estado: todos&quot; en un desplegable): el autor lo corregirá después de este paso; no se cambió nada.

## 5. En el servidor

`migrate` aplica `roles/0009` (agrega los tres permisos a Gerente y Empleado) y `pedidos/0001` (del paso 1); `collectstatic` publica `pedidos.css`.

## 6. Pendiente

- Revisar la pantalla en el navegador, sobre todo &quot;Limpiar filtros&quot; (JavaScript) y la fecha.
- Corregir el filtro de estados de varias pantallas (pedido del autor, después de este paso).
- El paso 3: crear un pedido a mano, con el botón &quot;Crear pedido&quot; y su caso de la dirección (como CP-1535).
