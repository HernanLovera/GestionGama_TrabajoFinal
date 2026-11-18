# Pruebas — Mutación 29 — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 1 (D-710 a D-728) |
| **Pruebas** | Las de inventario, descuentos, ventas y clientes que usan lotes; cada mutante corre las que deberían detectarlo |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_47.md](Pruebas_FVerde_Inventario_47.md) |
| **Método** | 52 mutantes del código del paso 1, en tres copias en paralelo; cada uno se aplica, se corren sus pruebas y se restaura |

---

## 1. Resultado

**Primera ejecución: 49 de 52 detectados.** Después de cerrar los huecos (aprobado por el autor, 13/11/2026): **51 de 51** (D06 dejó de aplicarse: el código que mutaba se quitó).

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| I01 | La carga en un producto no expirable | CP-321 |
| I02 | La carga en un producto dado de baja | CP-321 |
| I03 | La carga no avisa a descuentos | CP-313 |
| I04 | La carga avisa sin los lotes de antes | CP-1315 |
| I05 | La carga no cancela las reservas sin lote | CP-981 |
| I06 | Descontar ignora la baja | CP-508 |
| I07 | Descontar no avisa | CP-326 |
| I08 | Descontar avisa sin haber descontado | **Sobrevivió**; CP-1315, paso 7 (nuevo) |
| I09 | Descontar más de lo que tiene un lote | CP-323 |
| I10 | Descontar del lote ignora la baja | CP-508 |
| I11 | Descontar del lote no avisa | CP-1315 |
| I12 | Devolver en un no expirable | CP-739 |
| I13 | Devolver en un dado de baja | CP-508 |
| I14 | Devolver manda la promoción | CP-738 |
| I15 | Devolver no avisa | CP-738 |
| I16 | Quitar vencidos ignora la baja | CP-507 |
| I17 | Quitar vencidos no avisa | CP-328 |
| I18 | Quitar vencidos los descuenta otra vez | CP-328 |
| I19 | Quitar vencidos no cancela las reservas | CP-964 |
| I20 | Quitar el lote que vence hoy | CP-328 |
| I21 | Guardar no descuenta de los lotes | CP-341 |
| I22 | Fraccionar sin propuesta vacía | CP-347 |
| I23 | Fraccionar no descuenta los lotes | CP-344 |
| I24 | La propuesta sin redondear | CP-493 |
| I25 | El lote sin orden | CP-1314 |
| I26 | Borrar el producto no borra sus lotes | CP-1314 |
| I27 | La carga admite menos que el stock | CP-317 |
| I28 | Las unidades por cargar son el stock | CP-312 |
| D01 | El alta del descuento no calcula el estado | CP-510 |
| D02 | El alta del descuento no pide la promoción | CP-510 |
| D03 | El punto de contacto usa un descuento dado de baja | CP-1323 |
| D04 | El punto de contacto siempre pide la promoción | CP-738 |
| D05 | El punto de contacto no recalcula el estado | CP-313 |
| D06 | El punto de contacto no filtra los lotes de antes | **Sobrevivió: equivalente**. Un lote fuera de la anticipación antes de la carga sigue fuera (su fecha no cambia), así que nunca cuenta para la promoción. El filtro sobraba y se quitó (aprobado por el autor) |
| D07 | El descuento lee solo el primer lote | CP de la página de reserva (`test_la_pagina_de_un_descuento_por_expiracion`), al correrlo también con las pruebas de clientes |
| D08 | La tarea de descuentos no anuncia el fin | CP-521 |
| D09 | La tarea de descuentos se corta con una falla | CP-527 |
| T01 | La tarea de los lotes procesa dados de baja | CP-1318 |
| T02 | La tarea de los lotes se corta con una falla | CP-1319 |
| T03 | El detalle sin el producto | CP-1317 |
| T04 | La falla sin el producto | CP-1319 |
| T05 | La tarea de los lotes a las 00:00 | CP-1320 |
| V01 | La reserva descuenta de cualquier lote | CP-966 |
| V02 | La venta no quita los vencidos | `test_elimina_los_lotes_vencidos_antes_de_armar` |
| V03 | La orden cancelada no devuelve los lotes | `test_limite_del_plazo` (CP de la orden de pago) |
| V04 | El control de la reserva busca el lote sin el producto | **Sobrevivió**; CP-1325 (nuevo) |
| V05 | La orden no aparta los lotes | CP-713 |
| G01 | La migración pasa los lotes de descuentos dados de baja | CP-1322 |
| G02 | La base sin la fecha única por producto | CP-807 |
| P01 | `poblar_inventario` sin unidades por cargar | CP-1321 |
| P02 | `poblar_descuentos` con todos los descuentos activos | CP-534 |
| A01 | El admin modifica lotes | CP-529 |

## 2. Los huecos y cómo se cerraron

- **I08:** descontar de un producto sin lotes avisaba a descuentos. El resultado visible era el mismo; solo se notaba en la llamada. CP-1315 suma el paso 7: sin lotes, descontar no avisa.
- **V04:** antes cada descuento tenía sus lotes; ahora todos están en una tabla, y dos productos pueden tener lotes del mismo día. Ninguna prueba lo tenía. CP-1325: la reserva de un producto con 1 unidad en el lote del día se rechaza aunque otro producto tenga 20 ese mismo día.
- **D06:** equivalente. Se quitó el filtro del punto de contacto; D-717 no cambia.
