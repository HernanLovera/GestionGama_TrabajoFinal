# IMPL-184: el admin del módulo de pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (el admin) e inventario (la limpieza) |
| **Tipo de cambio** | Último paso del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 687 a 692, el documento, las pruebas y la implementación |
| **Decisiones** | D-1044 a D-1046 ([PRUEBAS_pedidos_modelos.md](../pruebas/PRUEBAS_pedidos_modelos.md)) |
| **Pruebas** | CP-1955 a CP-1957 (`apps/pedidos/tests/test_admin.py`); CP-1958 (`apps/proveedores/tests/test_comandos.py`) |

---

## 1. Qué se resolvió

- **Los pedidos en el admin**, solo para consultar: la lista (código, proveedor, estado, automático, usuario, creación y finalización; del más nuevo al más viejo; filtros por estado y por automático; búsqueda por código o proveedor) y el detalle de solo lectura, con sus productos. No se agrega, modifica ni borra nada, y nada se anuncia.
- **Limpiar el inventario** ya no se corta con pedidos en la base: los borra primero, con sus productos, y el resumen los cuenta.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/admin.py` | `PedidoAdmin` e `ItemPedidoInline`. |
| `apps/inventario/management/commands/poblar_inventario.py` | La limpieza borra los pedidos y los cuenta en el resumen. |
| Pruebas | Nuevo: `apps/pedidos/tests/test_admin.py`; CP-1958 en `apps/proveedores/tests/test_comandos.py`. |
| Documentos | D-1044 a D-1046 y CP-1955 a CP-1958. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_11.md](../pruebas/Pruebas_FRoja_Pedidos_11.md): 4 fallan, 2 pasan.
- [Pruebas_FVerde_Pedidos_11.md](../pruebas/Pruebas_FVerde_Pedidos_11.md): la suite completa, 3796 pasan, ninguna falla, 1 omitida (CP-281); después, el paso de la mutación.
- [Pruebas_Mutacion_Pedidos_11.md](../pruebas/Pruebas_Mutacion_Pedidos_11.md): 11 de 11 detectados.

## 4. Pendiente

- Con este paso termina el plan del módulo de pedidos.
