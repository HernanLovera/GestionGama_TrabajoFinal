# Pruebas — Mutación 24 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: corrección de las pautas (D-482 a D-493) |
| **Código mutado** | `apps/ventas/forms.py`, `apps/ventas/views/ventas.py`, `apps/ventas/views/registro.py`, `apps/ventas/views/cobro.py` y la plantilla de la confirmación del cobro |
| **Pruebas** | Las de las pantallas de ventas: `test_vistas_pautas.py`, `test_vistas_ventas.py`, `test_vistas_reservas.py`, `test_vistas_registro.py` y `test_vistas_cobro.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_24.md](Pruebas_FVerde_Ventas_24.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **24** |
| Detectados | **22** |
| Sobreviven | **2** (los dos equivalentes) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| P01 la pestaña desconocida no vuelve a ventas | Sobrevive | — |
| P02 el cajero inválido no vacía la lista | Detectado | CP-672 |
| P03 la fecha inválida no vacía la lista | Detectado | CP-672 |
| P04 la fecha válida no filtra | Detectado | CP-669 |
| P05 la vista no vacía la lista | Detectado | CP-672 |
| P06 la búsqueda con los espacios | Detectado | CP-939 |
| P07 los enlaces de ventas llevan los filtros vacíos | Detectado | CP-939 |
| P08 los enlaces de reservas sin el estado | Detectado | CP-940 |
| P09 los enlaces de reservas sin la pestaña | Detectado | CP-940 |
| P10 quitar no quita | Detectado | CP-941 |
| P11 el método desconocido se devuelve tal cual | Detectado | CP-942 |
| P12 el comentario inválido por defecto no es vacío | Detectado | CP-942 |
| P13 agregar no conserva el método ni el comentario | Detectado | CP-942 |
| P14 cancelar no lleva el método ni el comentario | Detectado | CP-943 |
| P15 volver no conserva el método ni el comentario | Detectado | CP-942 |
| P16 confirmar con error pierde lo cargado | Detectado | CP-772 |
| P17 el comprobante vencido pierde lo cargado | Detectado | CP-705 |
| P18 el comprobante vencido pierde el método | Sobrevive | — |
| P19 la orden de otro cajero | Detectado | CP-756 |
| P20 la simulación pasa el resultado tal cual | Detectado | CP-945 |
| P21 la simulación no controla la orden | Detectado | CP-944 |
| P22 el aviso acepta cualquier estado | Detectado | CP-754 |
| P23 el aviso que no es un diccionario | Detectado | CP-754 |
| P24 la consulta del cobro con la pantalla de carga | Detectado | CP-947 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| P01 la pestaña desconocida no vuelve a ventas | El formulario deja la pestaña tal como llegó. | **Equivalente:** la vista solo pregunta si la pestaña es "reservas"; cualquier otra muestra la de ventas. El control del formulario repite lo que ya hace la vista. |
| P18 el comprobante vencido pierde el método | Al volver de un comprobante vencido, el método no se toma del comprobante. | **Equivalente:** el comprobante solo existe en el cobro en efectivo (Mercado Pago usa una orden), así que el método recuperado siempre es "Efectivo", el mismo que el valor por defecto. |

**Además:** al volver de un comprobante vencido, la implementación recupera también el comentario que tenía (antes se perdía). Ninguna prueba lo verifica.

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mpv/`).
