# IMPL-073: consultar lotes (paso 12)

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos |
| **Tipo de cambio** | Cierre por trazabilidad: sin pruebas ni código nuevos |
| **Aprobado por** | Autor del proyecto (23/10/2026) |
| **Decisiones** | D-236, D-237, D-241, D-242 (paso 11b) |
| **Pruebas** | CP-449 a CP-456, del paso 11b, aprobadas desde la fase verde 13 de descuentos |
| **Documentación** | CU-97, CO-110 y su DSD, RNF-05 |

---

## 1. Qué se resolvió

El paso 12 del plan es consultar los lotes de un descuento por expiración (CU-97). La ventana de los lotes se implementó en el paso 11b (IMPL-067), porque desde ella se abre "Modificar lotes" (CU-91). Se revisaron CU-97, CO-110 y su DSD contra lo implementado y lo probado. Todo lo que piden ya está cubierto, así que el paso se cierra sin cambios en el código.

## 2. Trazabilidad

| Documentación | Dónde quedó cubierto |
|---|---|
| CU-97, paso 1: el gerente o el empleado pide los lotes de un descuento por expiración | El botón "Ver (N)" de la pestaña por expiración (D-236, CP-454) |
| CU-97, paso 2: los lotes, el nombre del producto, el precio de venta, el precio con el descuento y las unidades totales | La ventana de los lotes, con los lotes desde el que vence primero (D-237, CP-455) |
| CU-97 y CO-110, precondición: sesión iniciada como gerente o empleado | El permiso `descuentos.ver_descuentos` (D-237, CP-449 y CP-450) |
| DSD CO-110: `obtenerDescuento(id_descuento)`; si no existe, "el descuento no existe" | CP-453, que además cubre un descuento dado de baja y uno por plazo (D-242) |
| DSD CO-110: `obtenerLotes()` y `obtenerProductoAsociado()` devuelven el producto y la lista de lotes | CP-455 |
| DSD CO-110: sin lotes, "Error: el descuento no tiene lotes asignados" | La ventana se abre igual, informa "El descuento no tiene lotes cargados" y, con el permiso, ofrece "Modificar lotes" (D-237, CP-456 y CP-451) |
| CU-97, paso 4: el usuario da por terminada la consulta | "Cerrar" y la cruz de la ventana |

## 3. Cambios en la documentación

En "Cambios a realizar en la documentación del TF" de [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md) se agrega una fila:

- **DSD CO-110, alternativa sin lotes:** en lugar del error, se informa que el descuento no tiene lotes cargados y se ofrece modificarlos (D-237).

La fila de la precondición de CO-110, que exige al menos un lote, ya estaba desde el paso 11b.

## 4. Verificación

No hay cambios en el código. La última ejecución completa es la fase verde 17 de descuentos: **1152 pasan, 0 fallan, 7 omitidas**.

## 5. Próximo paso

Paso 13: modificar el descuento por expiración (CU-92).
