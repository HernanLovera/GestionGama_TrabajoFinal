# IMPL-172: el modelo del módulo de pedidos (paso 1)

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de pedidos (modelo); inventario (aumentar el stock de un empaquetado) |
| **Tipo de cambio** | Paso 1 del plan del módulo: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/11/2026): el plan del módulo (respuestas 520 a 529), las reglas del modelo (530 a 541), los documentos, las pruebas, la implementación, la migración con respaldo y los cambios de la mutación (542 a 545) |
| **Decisiones** | D-992 a D-999 ([PRUEBAS_pedidos_modelos.md](../pruebas/PRUEBAS_pedidos_modelos.md)); D-1000 ([PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)); modifica D-679 para DEP-01 |
| **Pruebas** | CP-1834 a CP-1851 (`apps/pedidos/tests/test_models.py`); CP-106, CP-1853 y CP-1854 (`apps/inventario/tests/test_models.py`); CP-1852 (`apps/proveedores/tests/test_models.py`) |
| **Documentación** | CU-03, CU-30, CU-101, CU-103, CU-104; CO-117 a CO-120; RF-22; modelo relacional (`Pedido`, `ItemPedido`); DEP-01 |

---

## 1. Qué se resolvió

- **`Pedido`:** el código (`PED-` y ocho dígitos), el usuario (vacío solo en el automático, con `es_automatico`), el proveedor, el estado (Pendiente, Recibido o Rechazado), la fecha y hora de creación y de finalización, la razón del rechazo (las cuatro de CU-104) con su aclaración opcional, y la consulta de la que salió (a lo sumo un pedido por consulta). El modelo y la base controlan que los datos correspondan al estado.
- **`ItemPedido`:** un producto empaquetado, una sola vez por pedido, con la cantidad (de 1 a 100.000) y el precio total (mayor a 0).
- **Recibir y rechazar**, con el pedido bloqueado y releído, solo uno pendiente. Recibir suma el stock de cada producto (todo o nada); los lotes de lo que vence quedan por cargar para la pantalla del paso 6. Rechazar guarda la razón y la aclaración, sin tocar el stock.
- **En inventario, `ProductoEmpaquetado.aumentar_stock(cantidad)`**, sobre el stock de la base.
- **Los puntos de contacto, ya reales:** un pedido pendiente frena la baja de sus productos y de su proveedor. CP-106 dejó de estar omitido.
- **El modelo relacional** cambia (los nombres de las fechas, los datos nuevos, las razones, lo que deja de ser obligatorio): anotado en la sección 5 del documento de pedidos y en `Extras/Cambios_pendientes_documentacion3.md` (1.1 y 1.11).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/models.py` | Antes vacío. `Pedido` (con `clean`, `recibir` y `rechazar`) e `ItemPedido`, con sus reglas de la base. |
| `apps/pedidos/migrations/0001_modelo_de_pedidos.py` | Nueva: las dos tablas con sus reglas. |
| `apps/pedidos/servicios.py` | Los dos puntos de contacto, reales. |
| `apps/inventario/models.py` | `ProductoEmpaquetado.aumentar_stock`. |
| `apps/pedidos/tests/` | Nueva: `conftest.py` y `test_models.py`; se borró `apps/pedidos/tests.py`, vacío. |
| `apps/inventario/tests/test_models.py`, `apps/proveedores/tests/test_models.py` | CP-106 sin omitir; las secciones 31 (inventario) y 24 (proveedores). |
| Documentos | `docs/Pedidos/` (nuevo), D-1000 y CP-1853/CP-1854 en inventario, CP-1852 en proveedores, los cambios al TF. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_1.md](../pruebas/Pruebas_FRoja_Pedidos_1.md): las pruebas de pedidos no cargan; en inventario y proveedores, 5 fallan.
- [Pruebas_FVerde_Pedidos_1.md](../pruebas/Pruebas_FVerde_Pedidos_1.md): la suite completa, 3576 pasan, ninguna falla, 6 omitidas.
- [Pruebas_Mutacion_Pedidos_1.md](../pruebas/Pruebas_Mutacion_Pedidos_1.md): 29 de 32; después de las respuestas 542 a 545, 31 de 31 y B02 quitado por equivalente.
- Después de la fase verde: los pasos agregados por la mutación y la migración rehecha sin `pedido_estado_valido`; pasan las 377 pruebas afectadas y los hooks.

## 4. Problemas y cambios durante el trabajo

- **Los nombres de las operaciones:** `recibir()` y `rechazar(razon, aclaracion)` sin el usuario: los anuncios los hace la pantalla con `ejecutar_operacion` (respuesta del autor a la pregunta 1).
- **Textos que nadie vería** (respuesta 540 y 541): el formato del código se controla sin un texto para el usuario, y `aumentar_stock` no controla la baja, porque un pedido pendiente ya la impide.
- **El `import` del modelo de pedidos** va adentro de las pruebas nuevas de inventario y proveedores, para que en la fase roja fallaran solo esas.
- **La migración `0001`** se rehízo en desarrollo para quitar una regla redundante (respuesta 545), con las tablas vacías y después del respaldo `respaldos/gamagestion_antes_pedidos_20261119.dump`.

## 5. En el servidor

`migrate` aplica `pedidos/0001`. No borra datos.

## 6. Pendiente

- El paso 2 (la pantalla de pedidos, con el botón del menú y el permiso).
- ~~DEP-01 en `docs/Inventario/pruebas/Dependencias_externas_inventario.md`~~: actualizado el mismo día (respuesta 546): DEP-01 es real desde este paso.
- Al terminar el módulo, corregir las pruebas que simulan pedidos (paso 9).
