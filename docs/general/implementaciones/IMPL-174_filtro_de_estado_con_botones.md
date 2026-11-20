# IMPL-174: el filtro de estado con botones en consultas y usuarios

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulos** | Gestión de proveedores (la pestaña de las consultas de disponibilidad) y gestión de usuarios (la pantalla de usuarios) |
| **Tipo de cambio** | Pedido del autor, al definir la pantalla de pedidos: decisiones, pruebas, fase roja, implementación (sin migración), fase verde y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/11/2026): las respuestas 560 a 562, los documentos, las pruebas y la implementación |
| **Decisiones** | D-1006 ([PRUEBAS_proveedores_pantallas.md](../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md), cambia D-886 y D-981); D-1007 ([PRUEBAS_usuarios_pantallas.md](../../Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), cambia D-607) |
| **Pruebas** | CP-1869 (`apps/proveedores/tests/test_vistas_consultas.py`), CP-1870 (`apps/usuarios/tests/test_usuarios.py`); adaptados CP-1581 paso 2 y CP-1586 paso 4 (consultas) |

---

## 1. Qué se resolvió

Las dos pantallas tenían el filtro de estado en un desplegable con &quot;Estado: todos&quot;. Ahora lo tienen con botones de opción, como ventas, inventario (su filtro de tipo) y pedidos, debajo de la búsqueda, y con el botón &quot;Limpiar filtros&quot;:

- **Consultas:** &quot;Todas&quot; (marcado de entrada), &quot;Pendientes&quot;, &quot;Respondidas&quot;, &quot;Finalizadas&quot; y &quot;Erróneas&quot;; &quot;Limpiar filtros&quot; vacía la búsqueda y deja marcado &quot;Todas&quot;.
- **Usuarios:** &quot;Todos&quot; (marcado de entrada), &quot;Pendientes&quot;, &quot;Activos&quot; e &quot;Inactivos&quot;; la fila de la búsqueda conserva &quot;Buscar por&quot;, y &quot;Limpiar filtros&quot; también lo vuelve a Nombre.
- En la dirección el estado viaja igual que antes: los enlaces existentes siguen funcionando.
- El &quot;Estado&quot; del stock de inventario (un desplegable de la grilla de atributos) se deja como está (respuesta 562).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/proveedores/views/consultas.py`, `apps/usuarios/views/usuarios.py` | La lista de los botones del estado, con sus rótulos en plural. |
| `apps/proveedores/templates/proveedores/consultas.html`, `apps/usuarios/templates/usuarios/usuarios.html` | Los botones de opción en lugar del desplegable, &quot;Limpiar filtros&quot; y su script; el formulario también reacciona al envío (en usuarios no lo hacía: sin eso, &quot;Limpiar filtros&quot; no volvía a pedir la lista). |
| `static/css/proveedores.css`, `static/css/usuarios.css` | Sale el estilo del desplegable; la separación entre la búsqueda y los botones. |
| Pruebas | CP-1869 y CP-1870 nuevos; CP-1581 paso 2 deja de verificar el desplegable. |
| Documentos | D-1006, D-1007, CP-1869, CP-1870 y los casos adaptados. |

## 3. Registros

- [Pruebas_FRoja_General_6.md](../pruebas/Pruebas_FRoja_General_6.md): 2 fallan y 71 pasan.
- [Pruebas_FVerde_General_6.md](../pruebas/Pruebas_FVerde_General_6.md): la suite completa, 3614 pasan, ninguna falla, 4 omitidas.
- [Pruebas_Mutacion_General_6.md](../pruebas/Pruebas_Mutacion_General_6.md): 9 de 9 detectados.

## 4. En el servidor

`collectstatic`, por los dos archivos de estilos.

## 5. Pendiente

- Probar &quot;Limpiar filtros&quot; en el navegador, en las dos pantallas (JavaScript).
