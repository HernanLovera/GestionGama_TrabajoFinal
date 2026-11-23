# Pruebas — Mutación 3 — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | Los logs de inventario y de descuentos (D-1145 a D-1150) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_registro.py`, `apps/inventario/tests/test_auditoria.py`, `apps/inventario/tests/test_vistas_lotes.py`, `apps/inventario/tests/test_tareas.py`, `apps/descuentos/tests/test_auditoria.py` y `apps/descuentos/tests/test_tareas.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_2.md](Pruebas_Mutacion_Auditoria_2.md) |
| **Implementación** | [IMPL-198](../implementaciones/IMPL-198_logs_de_inventario_y_descuentos.md) |
| **Método** | 42 mutantes en una copia del proyecto igual a él: 4 sobre `agregar_afectado` (`apps/auditoria/servicios.py`), 9 sobre `apps/inventario/auditoria.py`, 4 sobre `apps/descuentos/auditoria.py`, 12 sobre las vistas de inventario, 3 sobre el vencimiento de lotes (`apps/inventario/tasks.py`), 3 sobre las vistas de descuentos y 7 sobre la tarea de medianoche de descuentos (`apps/descuentos/tasks.py`). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Estas pruebas no vacían la base de prueba, así que se reusa entre mutantes. |

---

## 1. Resultado

**39 de 42 detectados y 3 equivalentes.** En la primera corrida, 32: sobrevivieron A02, P07, V05, V06, V07, T02 y W03, casos posibles que las pruebas no ejercitaban; se agregaron sus controles (respuestas 923 a 928). Los otros tres (P06, D01, P08) no cambian nada de lo que se ve.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| A01 | el afectado con todos sus datos, aunque no cambien | Detectado (CP-2061, CP-2062, CP-2067) |
| A02 | el afectado sin cambios también se suma | Detectado (CP-2067), con el control agregado (respuesta 923) |
| A03 | el afectado sin su identificación | Detectado (CP-2061, CP-2062, CP-2067) |
| A04 | el afectado igual en el antes y en el después | Detectado (CP-2061, CP-2062, CP-2067) |
| P01 | el producto sin leerlo de la base | Detectado (CP-2061, CP-2062, CP-2063, CP-2064) |
| P02 | el producto expirable sin sus lotes | Detectado (CP-2065, CP-2066, CP-2067) |
| P03 | los lotes sin ordenar por fecha | Detectado (CP-2066, CP-2067) |
| P04 | los lotes sin su cantidad | Detectado (CP-2065, CP-2066, CP-2067) |
| P05 | el paquete sin su fraccionado | Detectado (CP-2060, CP-2062, CP-2063) |
| P06 | la fórmula sin leerla de la base | Equivalente (ver observaciones) |
| P07 | se cuentan también los paquetes sin precio de compra | Detectado (CP-2068), con el control agregado (respuesta 924) |
| P08 | se cuentan también los fraccionados dados de baja | Equivalente (ver observaciones) |
| P09 | no se cuentan los fraccionados | Detectado (CP-2068) |
| D01 | el descuento sin leerlo de la base | Equivalente (ver observaciones) |
| D02 | el descuento por plazo sin sus productos | Detectado (CP-2070, CP-2071) |
| D03 | los productos sin ordenar | Detectado (CP-2070) |
| D04 | los productos sin su nombre | Detectado (CP-2070, CP-2071) |
| V01 | el alta de una clasificación sin instancia | Detectado (CP-2058) |
| V02 | la baja de una clasificación sin el antes | Detectado (CP-2059) |
| V03 | el alta de producto sin instancia | Detectado (CP-2060) |
| V04 | la modificación de producto sin el fraccionado afectado | Detectado (CP-2061) |
| V05 | la baja sin los descuentos del fraccionado | Detectado (CP-2062), con el control agregado (respuesta 925) |
| V06 | la baja con los descuentos ya dados de baja | Detectado (CP-2062), con el control agregado (respuesta 926) |
| V07 | el segundo descuento pisa al primero | Detectado (CP-2062), con el control agregado (respuesta 925) |
| V08 | el fraccionamiento sin el antes | Detectado (CP-2063) |
| V09 | el umbral sin el antes | Detectado (CP-2064) |
| V10 | toda carga de lotes como carga del sistema | Detectado (CP-463, CP-465, CP-466, CP-2066) |
| V11 | la carga y la modificación de lotes al revés | Detectado (CP-463, CP-465, CP-466, CP-480, CP-485, CP-489, CP-2065, CP-2066) |
| V12 | la fórmula sin el antes | Detectado (CP-2068) |
| T01 | el vencimiento sin el descuento afectado | Detectado (CP-2067) |
| T02 | el descuento afectado aunque esté dado de baja | Detectado (CP-2067), con el control agregado (respuesta 926) |
| T03 | el descuento afectado sin releerlo | Detectado (CP-2067) |
| W01 | el alta de descuento por plazo sin instancia | Detectado (CP-2070) |
| W02 | la activación sin el antes | Detectado (CP-2073) |
| W03 | el alta de descuento por expiración desde el producto sin instancia | Detectado (CP-2079), con el control agregado (respuesta 927) |
| X01 | la tarea sin registrar el log | Detectado (CP-2077, CP-2078) |
| X02 | el inicio y el fin al revés | Detectado (CP-521, CP-522, CP-527, CP-2077, CP-2078) |
| X03 | el log aunque el estado no cambie | Detectado (CP-523) |
| X04 | el antes tomado después del cambio | Detectado (CP-2077) |
| X05 | el log como hecho por un usuario | Detectado (CP-521, CP-522, CP-527, CP-1639, CP-2077, CP-2078) |
| X06 | sin el anuncio | Detectado (CP-521, CP-522, CP-527) |
| X07 | el cambio de estado sin transacción (si el log falla, el descuento cambia igual) | Detectado (CP-2078) |

## 2. Observaciones

- **Equivalentes.**
  - P06 (la fórmula sin releerla de la base) y D01 (el descuento sin releerlo): la vista guarda el mismo objeto que tiene en memoria (`FormulaCalculo.modificar` y los métodos de los descuentos hacen `save()` o `refresh_from_db()` sobre él), así que releerlo da los mismos datos.
  - P08 (contar también los fraccionados dados de baja): un fraccionado solo se da de baja junto con su paquete (`ProductoFraccionado.dar_baja` lo rechaza si el paquete sigue activo), y un paquete dado de baja ya queda fuera de la cuenta.
- **A02** (respuesta 923): CP-2067 suma SEL500 &quot;Sellador acrílico 500 g&quot;, cuyo descuento sigue activo después del vencimiento; su log no tiene descuento afectado.
- **P07** (respuesta 924): CP-2068 suma TAR008 &quot;Bolsa de tarugos 8 mm&quot;, sin precio de compra; la cantidad recalculada sigue siendo 3.
- **V05 y V07** (respuesta 925): CP-2062 suma la baja de SIL012 &quot;Caja de cartuchos de silicona x 12&quot;, cuyo fraccionado también tiene descuento; el log tiene los dos, con su nombre.
- **V06 y T02** (respuesta 926): CP-2062 y CP-2067 suman a LAT004 un descuento anterior ya dado de baja, que no figura en ningún log.
- **W03** (respuesta 927): CP-2079, nuevo, el alta del descuento por expiración desde la ventana que se abre después del alta de un producto.
- Los casos y las pruebas se aprobaron en la respuesta 928. Con ellos, en el proyecto pasan las 91 pruebas de auditoría de inventario y de descuentos y las de lotes; black pasa sin cambiar ningún archivo.
