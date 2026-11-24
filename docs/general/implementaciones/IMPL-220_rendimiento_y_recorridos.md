# IMPL-220: pruebas de rendimiento y recorridos completos de CU-27, CU-28 y CU-32

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulos** | Inventario, proveedores, usuarios, roles, ventas, descuentos, pedidos y clientes (pruebas y documentos); `Extras` |
| **Tipo de cambio** | Pruebas nuevas, pedidas por el autor, sobre funcionamiento que ya existía: decisiones, casos y pruebas, y una fase verde sin fase roja (no hubo cambios en el código) |
| **Aprobado por** | Autor del proyecto (24/11/2026): el pedido y las respuestas 1225 a 1246; los documentos, las pruebas y sus nombres (1247). |
| **Decisiones** | D-1296 ([PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md)), D-1297 ([PRUEBAS_general.md](../pruebas/PRUEBAS_general.md)) y D-1298 ([PRUEBAS_proveedores_pantallas.md](../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md)) |
| **Pruebas** | CP-2263 a CP-2274 |

---

## 1. Qué se agregó

- **El rendimiento de la modificación de la fórmula (D-1296, CP-2263).**
  - Con 1000 productos empaquetados y 200 fraccionados, la modificación se completa en menos de 2 minutos.
  - Se mide por la pantalla real, desde "Confirmar" hasta la respuesta, con el log y la notificación.
  - Además verifica el precio y la entrada del historial de cada uno de los 1200 productos, y que los 40 que se omiten no cambien.
- **Los recorridos completos de CU-27, CU-28 y CU-32 (D-1298, CP-2264 a CP-2266).**
  - Un caso por CU, por las pantallas y las tareas reales:
    - el catálogo que llega por correo;
    - el alta de un proveedor;
    - la consulta de disponibilidad con sus correos.
  - Están también en `Extras/Casos_recorrido_por_CU.md`.
- **El rendimiento del alta de cada módulo (D-1297, CP-2267 a CP-2274).**
  - Producto, proveedor, confirmar registro, rol, venta, descuento por plazo, pedido y cliente: cada uno responde en menos de 5 segundos (RNF-12).
  - La base ya tiene 1000 productos, 500 ventas, 200 clientes, 100 proveedores, 1000 logs y 100 usuarios. Ese volumen se carga una sola vez, con las operaciones reales del sistema, y se deshace al final.
  - Informes y auditoría no se miden, porque corren en segundo plano (respuesta 1246).
- **RNF-16:** anotado en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.8), para que el documento diga lo que hace el sistema. Las pantallas no se actualizan solas; solo lo hacen el panel de notificaciones y el cobro con Mercado Pago (respuesta 1227 b).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/comun/tests/test_rendimiento_altas.py` (nuevo) | Las ocho pruebas de las altas y la carga del volumen. |
| `apps/inventario/tests/test_vistas_formula.py` | CP-2263. |
| `apps/proveedores/tests/test_buzon.py`, `test_vistas_abm.py`, `test_vistas_consulta_manual.py` | CP-2264, CP-2265 y CP-2266. |
| `docs/general/pruebas/PRUEBAS_general.md` | D-1297. |
| Los documentos de pantallas de inventario, proveedores, usuarios, roles, ventas, descuentos, pedidos y clientes | Cada caso, con su trazabilidad; D-1296 en inventario y D-1298 en proveedores. |
| `Extras/Casos_recorrido_por_CU.md`, `Extras/Cambios_pendientes_documentacion3.md` | Los tres recorridos; RNF-16. |

## 3. Registros

- [Pruebas_FVerde_General_8.md](../pruebas/Pruebas_FVerde_General_8.md): 1717 pasan (comun, inventario y proveedores). Sin fase roja.
- Sin mutación: no hubo código nuevo que mutar.

## 4. Pendiente

- **Medir CP-2263 en el servidor** (respuesta 1238): con un entorno aparte para las pruebas, la base de prueba aparte y el permiso para crearla, que se quita al terminar.
- **El reporte de auditoría:** con 1000 logs tarda unos 2 minutos y medio en la PC, casi todo en WeasyPrint. No se mide, porque corre en segundo plano (1246). Si algún día hiciera falta acelerarlo, la opción que ataca la causa es armar el PDF con otra herramienta.
- **Después:** el paso de las pruebas de despliegue.
