# IMPL-186: la fecha de anulación y las fechas de la reserva

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Gestión de ventas (paso 2a del plan de informes) |
| **Tipo de cambio** | Decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11 y 21/11/2026): las respuestas 722 a 731, el documento, las pruebas, la implementación y la migración, y las respuestas 732 y 733 de la mutación |
| **Decisiones** | D-1052 a D-1054 y D-1056 a D-1058 ([PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-1055 ([PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | Nuevas: CP-1966 a CP-1971. Adaptadas: CP-587, CP-645 a CP-647, CP-649, CP-650, CP-652, CP-654, CP-764, CP-765 y CP-1704. Ampliadas: CP-792, CP-949, CP-965, CP-994, CP-1012 y CP-1664 |

---

## 1. Qué se resolvió

- **La venta anulada conserva su ganancia y su pérdida.** Un informe de un período en que la venta estuvo exitosa usa su ganancia, aunque se haya anulado después (respuesta 723).
- **La fecha y hora de anulación** (`fecha_hora_anulacion`): se completa con el reloj al anular. Una anulada la tiene y una exitosa no (respuestas 722 y 731).
- **La pérdida por anulación** (`perdida_anulacion`): es lo que se pierde al anular, el precio total menos la ganancia más la pérdida de la venta. En una devolución es 0. Una exitosa no la tiene y nunca es negativa.
- **Las fechas de la reserva:** `fecha_hora` pasa a llamarse `fecha_hora_reservado` (respuesta 726). `fecha_hora_finalizacion` es la fecha en que se confirmó o se anuló. Al confirmar toma la fecha y hora de la venta; al cancelar, a mano o automáticamente, toma el reloj. Una pendiente no la tiene y una finalizada sí.
- **Las pantallas:** la lista de ventas y Ver productos muestran "Pérdida por anulación" y "Fecha de anulación" solo en una venta anulada (respuesta 724). El detalle de la reserva muestra "Fecha de finalización" cuando la tiene.
- **Los datos que ya existían** (respuestas 725, 729 y 730), completados por la migración:
  - Una venta anulada toma su fecha como fecha de anulación, y su pérdida pasa a la pérdida por anulación.
  - Una reserva confirmada toma la fecha de su venta; una anulada, la suya.
  - Deshacer la migración devuelve las ventas anuladas como estaban.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `Venta`: los dos campos nuevos, sus reglas en `clean` y en la base, y `anular`. `Reserva`: el campo renombrado y el nuevo, su regla, el `clean` unificado, y `cancelar`, `controlar_estado` y `registrar_venta`. |
| `apps/ventas/servicios.py` | Las dos cancelaciones automáticas guardan la fecha de finalización; los filtros, con `fecha_hora_reservado`. |
| `apps/ventas/migrations/0007_fechas_de_anulacion_y_de_la_reserva.py` | Nueva. Aplicada con el permiso del autor, después del respaldo `gamagestion_antes_fechas_de_anulacion_20261121.dump`. |
| `apps/clientes/models.py` | La reserva desde el enlace, con `fecha_hora_reservado`. |
| `apps/ventas/admin.py`, `apps/ventas/views/ventas.py` | El orden de las reservas, con `fecha_hora_reservado`. |
| `apps/ventas/templates/ventas/partials/_tabla_ventas.html`, `_detalle_venta.html`, `_detalle_reserva.html`, `_tabla_reservas.html` | Los datos nuevos y el campo renombrado. |
| Pruebas | 21 archivos de ventas, clientes, descuentos, inventario e informes (los ayudantes con los datos nuevos y los casos de la tabla de arriba). |
| Documentos | D-1052 a D-1058 y CP-1966 a CP-1971. También `Extras/Casos_recorrido_por_CU.md` (CP-1704) y `Extras/Cambios_pendientes_documentacion3.md` (secciones 1.1, 1.3 y 1.12). |

## 3. Registros

- [Pruebas_FRoja_Ventas_44.md](../pruebas/Pruebas_FRoja_Ventas_44.md): 196 fallan, 328 no cargan y 879 pasan.
- [Pruebas_FVerde_Ventas_38.md](../pruebas/Pruebas_FVerde_Ventas_38.md): en la suite completa, 3831 pasan, ninguna falla y 1 queda omitida (CP-281). Después se hizo el cambio de CP-965.
- [Pruebas_Mutacion_Ventas_39.md](../pruebas/Pruebas_Mutacion_Ventas_39.md): 33 de 33 detectados (F02, con el cambio de CP-965).

## 4. Pendiente

- **Al desplegar:** la migración corre sobre la base del servidor y completa sus datos de la misma forma. Si se limpia la base, no hay datos que completar (respuesta 730).
- **Sigue:** el paso 2 del plan de informes, el cálculo de los datos del informe, con las preguntas que dependían de este paso.
