# Pruebas — Mutación 31 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con Mercado Pago (paso 10d), después de cerrar los huecos de la mutación 30 |
| **Pruebas agregadas** | CP-1008 a CP-1010 (modelo) y CP-1011 (pantallas), nuevos; CP-1001, CP-1002, CP-1004, CP-1005 y CP-1006, con pasos agregados (aprobados por el autor, 08/11/2026) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_30.md](Pruebas_Mutacion_Ventas_30.md) |
| **Método** | Los 14 mutantes que sobrevivían, en tres copias en paralelo, como en la mutación 30. Las pruebas nuevas no podían fallar en el proyecto, porque la implementación ya existía: su fase roja es esta corrida, en la que cada una falla con su mutante. |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| R09 no guarda los otros lotes apartados | Detectado | CP-1008 |
| O02 no bloquea los productos | Detectado | CP-1009 |
| O03 no bloquea la reserva | Detectado | CP-1009 |
| O04 no vuelve a controlar el estado | Detectado | CP-1009 |
| O05 no vuelve a controlar el stock | Detectado | CP-1010 |
| A01 no bloquea la reserva al aprobar | Sobrevive (equivalente) | — |
| C06 sin el registro de la falla | Detectado | CP-1006 |
| C07 el rechazo anunciado como falla | Detectado | CP-1001 |
| V04 Confirmar no vence antes | Detectado | CP-1004 |
| V05 Confirmar vuelve al cobro sin el permiso | Detectado | CP-1005 |
| V08 el rechazo al crear como falla | Detectado | CP-1011 |
| V14 al volver no controla la reserva | Detectado | CP-1002 |
| V29 los botones de la simulación siempre | Detectado | CP-1005 |
| P12 los botones de la simulación siempre | Detectado | CP-1005 |

Con esto, de los 77 mutantes del paso 10d se detectan 76. A01 es equivalente (ver la mutación 30). No quedan huecos.

En la fase verde 31, las pruebas agregadas pasan con el código del proyecto.

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/segunda10d/`).
