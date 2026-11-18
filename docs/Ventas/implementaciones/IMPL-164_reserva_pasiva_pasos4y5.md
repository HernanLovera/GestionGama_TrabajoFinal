# IMPL-164: la reserva pasiva, pasos 4 y 5 — el enlace de la promoción y la reserva vencida

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de clientes y de ventas |
| **Tipo de cambio** | Pasos 4 y 5 del plan de la reserva pasiva (D-928), hechos juntos por pedido del autor: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación. Cierra el plan. |
| **Aprobado por** | Autor del proyecto (17/11/2026): las reglas (respuestas 335 a 344), los casos (345), la corrección de dos casos y las pruebas (346, 347), la hora de referencia de los casos existentes (348 a 350), la implementación (351) y el caso agregado por la mutación (352, 353) |
| **Decisiones** | D-943 ([PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md)), D-944 ([PRUEBAS_clientes_pantallas.md](../../Clientes/pruebas/PRUEBAS_clientes_pantallas.md)), D-945 ([PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)), D-946 ([PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-1686 a CP-1697, nuevos; CP-923, con el mensaje nuevo; 34 casos existentes de las reservas, con la hora de referencia dentro de las 48 horas |
| **Documentación** | CU-79, CU-80, CU-81, CU-122, CU-126 |

---

## 1. Qué se resolvió

- **El enlace aparta lo reservado.** En un plazo, ofrece el stock menos las unidades reservadas. En una expiración, cada lote ofrece sus unidades menos las reservadas de ese lote (un lote sin unidades libres no aparece), y lo disponible nunca supera el stock menos todo lo reservado: las reservas por plazo no ocupan un lote, pero sí el stock. El encabezado muestra lo libre de cada lote. El error de una cantidad que no alcanza no cambia: al cliente no se le informan las reservas de otros.
- **Reservar con el enlace** vence antes los cobros de Mercado Pago pasados de plazo y cancela las reservas vencidas.
- **Después de reservar**, el mensaje dice además "Tu reserva queda disponible durante 48 horas.".
- **La reserva vencida.** El control común de cancelar, confirmar y cobrar, después de controlar el cobro en curso, controla el vencimiento: una reserva vencida se cancela como la tarea (con su anuncio y su correo) y el error dice "La reserva RVA-… se canceló: pasaron 48 horas desde que se hizo.". Una reserva vencida con un cobro en curso no se cancela. Si además su descuento dejó de estar vigente, gana el vencimiento.
- **La pestaña de reservas** cancela las vencidas antes de mostrar la lista.
- El correo de la promoción no cambia (respuesta 338).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/clientes/models.py` | `oferta_del_descuento`: lo disponible y los lotes sin lo reservado, con el tope del stock; `EnlaceReserva.reservar`: vence los cobros y cancela las vencidas antes. |
| `apps/clientes/views/clientes.py` | El mensaje después de reservar. |
| `apps/ventas/models.py` | `Reserva.controlar_estado`: el vencimiento; `Reserva.cancelar`: el rechazo se lanza al terminar la transacción, para que la cancelación por vencida quede hecha. |
| `apps/ventas/views/ventas.py` | `mostrar_reservas`: cancela las vencidas. |
| `apps/ventas/tests/test_reserva_pasiva.py` | CP-1686 a CP-1697. |
| `apps/clientes/tests/test_reserva_cliente.py` | CP-923, el mensaje nuevo. |
| `apps/ventas/tests/conftest.py`, `test_reservas.py`, `test_vistas_reservas.py`, `test_vistas_cancelar_reserva.py`, `test_confirmar_reserva.py`, `test_vistas_confirmar_reserva.py`, `test_cobro_reserva.py`, `test_cancelacion_automatica.py` | La hora de referencia de los casos existentes y la fecha de RVA-00000001 de la pestaña (respuestas 348 y 349). |
| Documentos de pruebas de clientes y ventas | D-943 a D-946, las secciones 15 y 20 (clientes) y 27 y 19 (ventas), los casos que cambian y las tablas. |

Sin migraciones.

## 3. Registros

- [Pruebas_FRoja_Ventas_43.md](../pruebas/Pruebas_FRoja_Ventas_43.md): 11 pruebas fallan; CP-1694 pasa (ya era así).
- [Pruebas_FVerde_Ventas_37.md](../pruebas/Pruebas_FVerde_Ventas_37.md): la suite completa, 3334 pasan, ninguna falla.
- [Pruebas_Mutacion_Ventas_38.md](../pruebas/Pruebas_Mutacion_Ventas_38.md): los 12 mutantes, detectados (E06 con CP-1697).

## 4. Pendiente

- **El plan de la reserva pasiva queda terminado.** Falta anotar los cambios al TF en `Extras/Cambios_pendientes_documentacion3.md` (D-312 deja de valer; CU-79, CU-80, CU-81, CU-122, CU-126, CU-76 y CU-25).
- **La caja blanca** de la reserva pasiva quedó para más adelante, por decisión del autor.
