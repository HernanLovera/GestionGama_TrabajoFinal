# IMPL-209: los recorridos completos de auditoría y CP-281

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría (paso 9): los recorridos completos; con CP-281 de inventario y los estados vacíos de los documentos |
| **Tipo de cambio** | Paso 9 del plan del módulo: decisiones, pruebas y fase verde, sin cambios en el código del sistema |
| **Aprobado por** | Autor del proyecto (23/11/2026): los recorridos de CU-60 y CU-62, sin CU-61 (1077 a 1079); activar y completar la prueba omitida (pedido del autor); los 53 estados vacíos (1081); CP-281 (1080); las pruebas y los documentos (1082). |
| **Decisiones** | D-1237 ([PRUEBAS_auditoria_pantalla_reportes.md](../pruebas/PRUEBAS_auditoria_pantalla_reportes.md)) |
| **Pruebas** | CP-2198, CP-2199 y CP-281 |

---

## 1. Qué se resolvió

- **Los recorridos completos** de CU-60 (CP-2198: con logs que dejan operaciones reales por las pantallas, la gerente genera un reporte y lo recibe por correo) y de CU-62 (CP-2199: la gerente abre un reporte y lo descarga). CU-61 no lleva recorrido (1077); CU-63 ya lo tenía (CP-2162); CU-64 a CU-69, tampoco.
- **CP-281, la única prueba omitida de la suite**, completa y activa: la baja de un producto con un descuento real, sin simuladores. Debió completarse al cerrar el módulo de proveedores.
- **53 casos con el estado vacío** en los documentos de 7 módulos (CP-1636 a CP-1659, CP-1681 a CP-1697 y CP-1710 a CP-1721), marcados &quot;Aprobada&quot;: sus pruebas existían y pasaban; el estado había quedado sin completar.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/tests/test_generar_reporte.py` | El recorrido de CU-60 (CP-2198). |
| `apps/auditoria/tests/test_vistas_reportes.py` | El recorrido de CU-62 (CP-2199). |
| `apps/inventario/tests/test_vistas_baja_producto.py` | CP-281, sin la marca de omitida, con sus datos y sus verificaciones. |
| Documentos | D-1237 y CP-2199 en [PRUEBAS_auditoria_pantalla_reportes.md](../pruebas/PRUEBAS_auditoria_pantalla_reportes.md); CP-2198 en [PRUEBAS_auditoria_generar_reporte.md](../pruebas/PRUEBAS_auditoria_generar_reporte.md); CP-281 en `docs/Inventario/pruebas/PRUEBAS_inventario_pantallas.md`; los 53 estados, en 13 documentos de clientes, descuentos, inventario, proveedores, roles, usuarios y ventas. En `Extras/Casos_recorrido_por_CU.md`, CP-2198 y CP-2199. |

## 3. Problemas

- **La revisión de las pruebas omitidas** encontró, además de CP-281, los 53 estados vacíos (con un script que compara los casos de los documentos con los de las pruebas).
- **La base de prueba reusada en el proyecto** había perdido los roles y los permisos (una corrida con pruebas transaccionales vacía las tablas): las tres pruebas fallaron hasta crear la base.
- **Ruff marca el orden de dos importaciones** de `test_vistas_baja_producto.py`, que ya estaba así; el hook no revisa las pruebas y no se tocó.

## 4. Registros

- [Pruebas_FRoja_Auditoria_14.md](../pruebas/Pruebas_FRoja_Auditoria_14.md): las tres pasan sin agregar código (CP-281 estaba omitida).
- [Pruebas_FVerde_Auditoria_14.md](../pruebas/Pruebas_FVerde_Auditoria_14.md): suite completa, 4101 pasan, ninguna falla y ninguna omitida.
- Sin mutación: no cambia el código del sistema.

## 5. Pendiente

- **Paso 10:** el despliegue.
