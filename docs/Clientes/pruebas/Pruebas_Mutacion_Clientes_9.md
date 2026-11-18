# Pruebas — Mutación 9 — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5 del plan, D-465 a D-481) |
| **Código mutado** | `apps/clientes/models.py` (el enlace, la oferta y el alta), `apps/ventas/models.py` (la fecha del lote en el item), `apps/clientes/forms.py` y `apps/clientes/views/clientes.py` |
| **Pruebas** | Todas las de `apps/clientes/tests` y `apps/ventas/tests/test_models.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_9.md](Pruebas_FVerde_Clientes_9.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. El script de la página no se muta: las pruebas no lo ejecutan (D-470). |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **46** |
| Detectados | **42** |
| Sobreviven | **4** (3 equivalentes y 1 hueco) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| M01 el enlace vale 25 horas | Detectado | CP-912 |
| M02 no controla que el correo haya salido | Detectado | CP-911 |
| M03 no controla al cliente dado de baja | Detectado | CP-911 |
| M04 no controla el enlace usado | Detectado | CP-913 |
| M05 a las 24 horas justas ya venció | Detectado | CP-912 |
| M06 no bloquea el enlace | Detectado | CP-933 |
| M07 no bloquea al cliente | Detectado | CP-934 |
| M08 ofrece aunque el descuento no se aplique | Detectado | CP-914 |
| M09 ofrece los productos dados de baja | Detectado | CP-910 |
| M10 ofrece los productos sin precio | Detectado | CP-910 |
| M11 ofrece los productos sin unidades | Detectado | CP-910 |
| M12 en una expiración, lo disponible es el stock | Detectado | CP-909 |
| M13 los productos sin ordenar por nombre | Detectado | CP-910 |
| M14 no bloquea los productos | Sobrevive | — |
| M15 el alta no compara lo mostrado | Detectado | CP-935 |
| M16 el alta no controla lo disponible | Detectado | CP-935 |
| M17 el alta no bloquea | Detectado | CP-933 |
| M18 el item sin la fecha del lote | Detectado | CP-931 |
| M19 los lotes desde el que vence último | Detectado | CP-931 |
| M20 el descuento se redondea hacia arriba | Detectado | CP-930 |
| M21 el enlace no queda usado | Detectado | CP-930 |
| M22 la reserva queda confirmada | Detectado | CP-930 |
| M23 el alta acepta sin productos | Detectado | CP-935 |
| V01 no exige la fecha del lote | Detectado | CP-932 |
| V02 admite la fecha en cualquier item | Detectado | CP-932 |
| F01 acepta sin productos | Detectado | CP-916 |
| F02 la cantidad vacía no es obligatoria | Detectado | CP-917 |
| F03 acepta la cantidad 0 | Detectado | CP-917 |
| F04 acepta decimales en cualquier producto | Detectado | CP-918 |
| F05 acepta tres decimales | Detectado | CP-918 |
| F06 acepta una unidad más de lo disponible | Detectado | CP-919 |
| F07 no compara lo mostrado | Detectado | CP-921 |
| F08 un precio mostrado NaN | Sobrevive | — |
| F09 una cantidad NaN | Detectado | CP-927 |
| W01 los lotes con el año | Detectado | CP-909 |
| W02 sin el singular de una unidad | Detectado | CP-909 |
| W03 el total suma las filas sin marcar | Detectado | CP-915 |
| W04 la cantidad empieza vacía | Detectado | CP-915 |
| W05 el precio con descuento es el original | Detectado | CP-908 |
| W06 la confirmación sin el total | Detectado | CP-922 |
| W07 otro detalle del anuncio | Detectado | CP-923 |
| W08 la falla se anuncia como realizada | Detectado | CP-926 |
| W09 Cancelar informa la hora del envío | Detectado | CP-928 |
| W10 lo que cambió al registrar no se agrega | Sobrevive | — |
| W11 el error general al registrar no se agrega | Sobrevive | — |
| W12 la cantidad enorme da error del servidor | Detectado | CP-927 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| F08 un precio mostrado NaN | El formulario no descarta un precio mostrado "NaN" antes de compararlo. | **Equivalente:** "NaN" nunca es igual al precio actual, así que igual se avisa que los datos cambiaron (CP-927, paso 6). |
| W10 lo que cambió al registrar no se agrega | Si el alta rechaza una cantidad que ya no alcanza, la vista no agrega ese error al formulario. | **Equivalente:** antes la vista vuelve a validar con los datos del momento, y esa validación ya informa el mismo error (CP-936). |
| W11 el error general al registrar no se agrega | Ídem con el aviso de que los datos cambiaron. | **Equivalente,** por lo mismo. |
| M14 no bloquea los productos | El alta lee los productos sin bloquearlos. | **Hueco.** D-479 pide bloquearlos para que el precio, el stock y los lotes se lean de una sola vez, aunque otra operación los esté cambiando (una venta, una carga de lotes). Ninguna prueba hace una operación así al mismo tiempo que la reserva. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m9/`).
