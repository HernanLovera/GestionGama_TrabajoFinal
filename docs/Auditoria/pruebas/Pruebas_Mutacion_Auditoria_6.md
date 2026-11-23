# Pruebas — Mutación 6 — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | Los logs de proveedores y de pedidos (D-1167 a D-1176) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_registro.py` y las pruebas de auditoría de proveedores, pedidos, descuentos, ventas y usuarios (`test_auditoria.py` de cada uno) |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_5.md](Pruebas_Mutacion_Auditoria_5.md) |
| **Implementación** | [IMPL-201](../implementaciones/IMPL-201_logs_de_proveedores_y_pedidos.md) |
| **Método** | 40 mutantes en una copia del proyecto igual a él: 8 sobre `apps/proveedores/auditoria.py`, 12 sobre `apps/proveedores/models.py` (los logs del catálogo, las consultas, la respuesta, el cierre y su falla), 3 sobre la reposición y el catálogo por correo, 4 sobre las vistas de proveedores, 10 sobre los pedidos y 3 sobre el anuncio de las fallas de los pasos anteriores. Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Estas pruebas no vacían la base de prueba, así que se reusa entre mutantes. |

---

## 1. Resultado

**39 de 40 detectados y 1 equivalente.** En la primera corrida, 37: sobrevivieron M09 y M10, la falla del cierre de una consulta (D-1176), que ninguna prueba ejercitaba, y se agregó su control (respuesta 981); A01 no cambia nada de lo que se ve.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| A01 | el proveedor sin leerlo de la base | Equivalente (ver observaciones) |
| A02 | el catálogo con todas las filas, aunque no cambien | Detectado (CP-2117, CP-2119) |
| A03 | el catálogo sin las filas de antes | Detectado (CP-2117, CP-2119) |
| A04 | el catálogo sin el archivo | Detectado (CP-2115, CP-2117) |
| A05 | la consulta sin sus proveedores | Detectado (CP-2121, CP-2122) |
| A06 | la consulta sin sus productos | Detectado (CP-2121, CP-2122) |
| A07 | la respuesta sin sus productos | Detectado (CP-2123) |
| A08 | los proveedores de la consulta al revés | Detectado (CP-2121) |
| M01 | la carga del catálogo sin su log | Detectado (CP-2115, CP-2117, CP-2118) |
| M02 | la carga del catálogo como del sistema siempre | Detectado (CP-2115) |
| M03 | la consulta manual sin su log | Detectado (CP-2121) |
| M04 | la reposición sin su log | Detectado (CP-2122) |
| M05 | el cierre sin su log | Detectado (CP-2123, CP-2125) |
| M06 | la finalización sin su log | Detectado (CP-2126) |
| M07 | la respuesta sin su log | Detectado (CP-2123, CP-2124) |
| M08 | la modificación manual sin su log | Detectado (CP-2119) |
| M09 | el cierre que falla corta la respuesta | Detectado (CP-2134), con el control agregado (respuesta 981) |
| M10 | el cierre que falla se anuncia como realizado | Detectado (CP-2134), con el control agregado (respuesta 981) |
| S01 | la reposición que falla corta la operación | Detectado (CP-2122) |
| S02 | la reposición que falla se anuncia como realizada | Detectado (CP-2122) |
| B01 | el catálogo por correo que falla sin su anuncio | Detectado (CP-2118) |
| V01 | el alta de proveedor sin instancia | Detectado (CP-2115) |
| V02 | la modificación de proveedor sin el antes | Detectado (CP-2116) |
| V03 | la baja de proveedor sin el antes | Detectado (CP-2116) |
| V04 | la aplicación del precio sin el antes | Detectado (CP-2120) |
| P01 | el pedido sin sus productos | Detectado (CP-2127, CP-2129, CP-2130) |
| P02 | el pedido sin la consulta afectada | Detectado (CP-2129, CP-2130) |
| P03 | el pedido automático con el nombre del manual | Detectado (CP-2130) |
| P04 | la llegada sin los productos | Detectado (CP-2131) |
| P05 | el segundo producto de la llegada pisa al primero | Detectado (CP-2131) |
| P06 | el pedido manual sin su log | Detectado (CP-2127, CP-2128) |
| P07 | el pedido desde la consulta sin su log | Detectado (CP-2129, CP-2130) |
| P08 | el log del pedido después del correo | Detectado (CP-2128) |
| P09 | la llegada sin el antes | Detectado (CP-2131) |
| P10 | el rechazo sin el antes | Detectado (CP-2132) |
| F01 | la falla del descuento sin su anuncio | Detectado (CP-2133) |
| F02 | la falla de la cancelación sin su anuncio | Detectado (CP-2133) |
| F03 | la falla del vencimiento de registro sin su anuncio | Detectado (CP-2133) |
| M11 | el antes del catálogo tomado después de cargarlo | Detectado (CP-2115, CP-2117) |
| M12 | el antes de la respuesta tomado después | Detectado (CP-2123) |

## 2. Observaciones

- **A01** (el proveedor sin releerlo de la base), equivalente (respuesta 981): `Proveedor.crear` devuelve el proveedor recién guardado, `modificar` guarda el objeto de la vista y `dar_baja` lo relee y lo guarda.
- **M09 y M10** (respuesta 981): CP-2134, nuevo, hace fallar el log del cierre: la respuesta del último proveedor queda registrada, la consulta sigue pendiente, la página del proveedor no muestra el aviso de falla y el cierre se anuncia como fallido.
- **F01 a F03** (el anuncio de las fallas de las tareas de los pasos anteriores, D-1174) los detecta CP-2133, con un paso en las pruebas de auditoría de descuentos, de ventas y de usuarios.
