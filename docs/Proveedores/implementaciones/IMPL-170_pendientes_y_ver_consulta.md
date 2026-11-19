# IMPL-170: los pendientes del proveedor y la ventana de la consulta (paso 11)

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores |
| **Tipo de cambio** | Paso 11 del plan del módulo: decisiones, pruebas, fase roja, implementación (sin migración), fase verde y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/11/2026): las reglas (respuestas 497 a 507), los documentos, las pruebas y la implementación |
| **Decisiones** | D-985 a D-987 ([PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)); cambian D-801, D-803 y D-885, y amplían D-977 |
| **Pruebas** | CP-1814 a CP-1818 y CP-1823 (`test_vistas_proveedores.py`, secciones 51 y 53), CP-1819 a CP-1822 y CP-1824 (`test_vistas_consultas.py`, secciones 52 y 53); adaptados CP-1445, CP-1446, CP-1581 y CP-1582 |
| **Documentación** | CU-37, CU-41, CO-43, CO-47, RF-09, RF-10 |

---

## 1. Qué se resolvió

- **Los pendientes del proveedor (CU-37):** la columna "Pedidos/Consultas pendientes" y su botón "Ver pendientes" abren la ventana "Pendientes de &lt;proveedor&gt;", también para un proveedor dado de baja. Muestra las consultas Pendiente o Respondida en las que participa (por código: fecha, estado, lo que respondió el proveedor y un "Ver" que abre esa consulta) y los pedidos pendientes que devuelve el punto de contacto con pedidos (hoy, siempre ninguno); sin unas u otros, "No hay consultas de disponibilidad pendientes." y "No hay pedidos pendientes.".
- **La ventana de la consulta (CU-41):** la columna "Datos de consulta" y su botón "Ver consulta" abren la ventana "Consulta CON-…": cuándo y quién la hizo (o "automática"), el estado, el vencimiento y el mensaje (solo en las manuales); los productos consultados con sus cantidades (por nombre) y los proveedores consultados con su respuesta (por nombre). Solo la X y "Cerrar".
- **Las dos ventanas** necesitan el permiso de ver proveedores, cierran las consultas vencidas antes de mostrarse y no se anuncian.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/proveedores/views/proveedores.py` | `pendientes_proveedor`. |
| `apps/proveedores/views/consultas.py` | `ver_consulta`. |
| `apps/proveedores/urls.py` | `<pk>/pendientes/` y `consultas/<pk>/`. |
| `apps/proveedores/templates/proveedores/partials/_modal_pendientes_proveedor.html` | Nueva: la ventana de los pendientes. |
| `apps/proveedores/templates/proveedores/partials/_modal_consulta.html` | Nueva: la ventana de la consulta. |
| `apps/proveedores/templates/proveedores/partials/_tabla_proveedores.html` | La columna y el botón "Ver pendientes". |
| `apps/proveedores/templates/proveedores/partials/_tabla_consultas.html` | La columna y el botón "Ver consulta". |
| `apps/proveedores/tests/` | `test_vistas_proveedores.py` y `test_vistas_consultas.py`. |
| Documentos | D-985 a D-987, las secciones 51 a 53, los cambios al TF (también en `Extras/Cambios_pendientes_documentacion3.md`, 1.7) y CP-1823 y CP-1824 en `Extras/Casos_recorrido_por_CU.md`. |

## 3. Registros

- [Pruebas_FRoja_Proveedores_26.md](../pruebas/Pruebas_FRoja_Proveedores_26.md): 15 fallan y 64 pasan.
- [Pruebas_FVerde_Proveedores_20.md](../pruebas/Pruebas_FVerde_Proveedores_20.md): la suite completa, 3523 pasan, ninguna falla, 7 omitidas.
- [Pruebas_Mutacion_Proveedores_19.md](../pruebas/Pruebas_Mutacion_Proveedores_19.md): 28 de 28 detectados.

## 4. Problemas y cambios durante el trabajo

- **CP-1818 y CP-1822** pedían "sin sesión" con el mismo cliente de pruebas que ya tenía la sesión del empleado: no probaban lo que decían. Al implementar se vio y se corrigieron (un cliente nuevo, sin sesión), mostrado al autor en el diff.

## 5. En el servidor

Nada especial: no hay migración. Se actualiza como siempre.

## 6. Pendiente

- Revisar en el navegador las dos ventanas nuevas (no se agregaron estilos: usan los de las ventanas del catálogo y del análisis).
- **Al implementar el módulo de pedidos** (pedido del autor, 19/11/2026): corregir todos los casos de prueba que hoy simulan algo de pedidos (en proveedores, inventario y usuarios), entre ellos los de esta ventana (CP-1814 a CP-1818 y CP-1823, que simulan el punto de contacto), y agregar al menos un caso con pedidos reales. Si la ventana pasa a mostrar más datos de cada pedido, cambian también D-985 y sus casos.
- El paso 13 (admin y `poblar_proveedores`); el 10 espera al módulo de pedidos.
