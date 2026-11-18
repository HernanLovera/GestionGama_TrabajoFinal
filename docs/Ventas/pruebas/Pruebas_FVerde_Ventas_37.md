# Pruebas — Fase verde 37 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | La reserva pasiva, pasos 4 y 5: el enlace de la promoción con unidades reservadas, y la reserva vencida en la pestaña, al confirmarla y al cancelarla |
| **Pruebas** | `apps/ventas/tests/test_reserva_pasiva.py` (CP-1686 a CP-1697), `apps/clientes/tests/test_reserva_cliente.py` (CP-923) y los casos de las reservas con la hora de referencia nueva |
| **Documentos de pruebas** | [PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md) (D-943, sección 15), [PRUEBAS_clientes_pantallas.md](../../Clientes/pruebas/PRUEBAS_clientes_pantallas.md) (D-944, sección 20), [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-945, sección 27), [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-946, sección 19) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_43.md](Pruebas_FRoja_Ventas_43.md) |
| **Implementación** | [IMPL-164](../implementaciones/IMPL-164_reserva_pasiva_pasos4y5.md) |
| **Cambios en el proyecto** | La implementación y la hora de referencia de los casos existentes (respuestas 348 a 351) y CP-1697, agregado por la mutación (respuesta 352 y 353), 17/11/2026. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa: **3334 pasan, 0 fallan y 7 omitidas.** Pasan las 11 pruebas que fallaban en la fase roja. Los hooks de pre-commit pasan; no hay migraciones pendientes.

Después, el caso agregado por la mutación (CP-1697, respuesta 353): `test_reserva_pasiva.py` entero, **32 pasan.** Los hooks pasan.

## 2. Lo que cambió desde la fase roja

- Las 11 pruebas que fallaban pasan.
- **Al correr las pruebas de clientes y de ventas en la copia, 28 pruebas de casos existentes fallaban**: sus reservas tienen fechas fijas (del 26/10, del 03/11 al 05/11 o del 10/11) y las pruebas corrían con la hora real, o con una hora posterior a las 48 horas; para la regla nueva, esas reservas ya vencieron. El sistema hacía lo correcto, pero corregir lo esperado les habría hecho probar otra cosa. El autor aprobó darles una hora de referencia dentro de las 48 horas de sus reservas, sin cambiar sus datos ni lo esperado (respuesta 348):
  - CP-792 a CP-796: el 04/11/2026 a las 10:00.
  - CP-800 (paso 4), CP-959, CP-960 (paso 3), CP-969, CP-986, CP-991, CP-1660 y CP-1665: la cancelación previa, el 10/11/2026 a las 10:00.
  - CP-968, CP-977 y CP-991: el descuento se controla el 12/11/2026 a las 08:00; CP-1667: la confirmación, el 12/11/2026 a las 08:59.
  - **La pestaña** (CP-778, CP-781, CP-782, CP-785) y la ventana de cancelación (CP-798, CP-800 a CP-802, CP-804): sus dos reservas pendientes estaban a 49 horas una de otra; RVA-00000001 pasa del 03/11 al 04/11/2026 a las 10:00 y la referencia, del viernes 06/11 a las 10:00 al jueves 05/11/2026 a las 12:00, en los 23 casos que comparten esos datos (respuesta 349).
  - Si una reserva venció y además su descuento dejó de estar vigente, gana el vencimiento (respuesta 350).
- **La implementación cambió una vez**: `cancelar` no controla la reserva fuera del bloqueo (así rompía CP-998, que espera que una cancelación aguarde a la aprobación de un cobro); guarda el rechazo y lo lanza al terminar la transacción, para que la cancelación por vencida quede hecha.
