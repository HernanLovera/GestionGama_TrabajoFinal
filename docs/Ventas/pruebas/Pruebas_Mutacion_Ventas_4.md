# Pruebas: verificación por mutación, Ventas, ejecución 4

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: paso 2, armar y registrar la venta |
| **Pruebas** | `apps/ventas/tests` y `apps/descuentos/tests/test_servicios.py` |
| **Fase verde** | [Pruebas_FVerde_Ventas_4.md](Pruebas_FVerde_Ventas_4.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas del paso 2, se aplicó cada mutación por separado: un cambio chico en una regla de `repartir_en_descuentos`, de `Venta.armar` o de `Venta.registrar`. Después de cada mutación se corrieron las pruebas del modelo de ventas y las de los servicios de descuentos (43 mutaciones; las de los dos módulos corrieron juntas). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | CP que la detectan | Resultado |
|---|---|---|---|---|
| V01 | un código repetido no suma: queda la última carga | CP-606 | CP-606 (1 casos) | Detectada |
| V02 | una venta sin productos no se rechaza | CP-608 | CP-608 (2 casos) | Detectada |
| V03 | no se eliminan los lotes vencidos | CP-614 | CP-614, CP-625 (2 casos) | Detectada |
| V04 | se puede cargar un producto dado de baja | CP-609 | CP-609, CP-623 (2 casos) | Detectada |
| V05 | se puede cargar un producto sin precio de venta | CP-610 | CP-610, CP-613 (2 casos) | Detectada |
| V06 | se acepta la cantidad 0 | CP-611 | CP-611, CP-613 (2 casos) | Detectada |
| V07 | un empaquetado por peso acepta decimales | CP-611 | CP-611 (1 casos) | Detectada |
| V08 | se aceptan más de dos decimales | CP-611 | CP-611 (1 casos) | Detectada |
| V09 | no se puede vender todo el stock | CP-612 | CP-612, CP-614, CP-627 (4 casos) | Detectada |
| V10 | el error de stock no informa las unidades existentes | CP-612 | CP-612, CP-614, CP-623, CP-627 (5 casos) | Detectada |
| V11 | se informa solo el primer error | CP-613 | CP-613 (1 casos) | Detectada |
| V12 | el item no lleva el porcentaje del descuento | CP-605 | CP-605, CP-606, CP-607, CP-614, CP-615, CP-616, CP-617, CP-618, CP-619, CP-621, CP-622, CP-623, CP-625, CP-626, CP-627, CP-628 (17 casos) | Detectada |
| V13 | el monto se redondea hacia abajo | CP-605 | CP-628 (1 casos) | Detectada |
| V14 | el subtotal se redondea hacia abajo | CP-605 | CP-628 (1 casos) | Detectada |
| V15 | el nombre copiado es el código | CP-605 | CP-605, CP-607, CP-615, CP-616, CP-621, CP-623 (6 casos) | Detectada |
| V16 | el subtotal de la venta suma los totales de los items | CP-605 | CP-605, CP-607, CP-615, CP-616, CP-619, CP-621 (6 casos) | Detectada |
| G03 | un comentario vacío no se guarda nulo | CP-618 | CP-618 (1 casos) | Detectada |
| G04 | no se bloquean los productos | CP-627 | CP-627 (1 casos) | Detectada |
| G05 | no se compara con la venta mostrada | CP-623, CP-624 | CP-623, CP-624, CP-625 (9 casos) | Detectada |
| G06 | no se compara el nombre | CP-623 | CP-623 (1 casos) | Detectada |
| G07 | no se compara el descuento | CP-623 | CP-623 (1 casos) | Detectada |
| G08 | no se compara el precio unitario | CP-624 | CP-624 (1 casos) | Detectada |
| G09 | se vuelve a armar con la fecha de hoy y no la del registro | CP-625 | CP-625 (1 casos) | Detectada |
| G10 | el costo del fraccionado no se divide por el contenido | CP-615 | CP-615, CP-620 (2 casos) | Detectada |
| G11 | el costo se redondea por item | CP-620 | CP-620 (1 casos) | Detectada |
| G12 | la diferencia negativa no se registra como pérdida | CP-619 | CP-619 (1 casos) | Detectada |
| G13 | no se descuenta el stock | CP-615 | CP-615, CP-621, CP-622, CP-623, CP-627 (5 casos) | Detectada |
| G14 | al vender un fraccionado se descuenta su paquete | CP-615 | CP-615, CP-620 (3 casos) | Detectada |
| G15 | registrar no es una sola transacción | CP-625, CP-627 | CP-625, CP-626, CP-627 (3 casos) | Detectada |
| G16 | las cantidades de los items de un producto no se suman | CP-621 | CP-621 (1 casos) | Detectada |
| G17 | no se guarda la fecha y hora recibida | CP-615 | CP-615 (1 casos) | Detectada |

**31 de 31 detectadas.**

No sobrevive ninguna mutación. Respecto de la ejecución 3 ([Pruebas_Mutacion_Ventas_3.md](Pruebas_Mutacion_Ventas_3.md)): V13 y V14 ahora las detecta CP-628, y G01 y G02 ya no se aplican, porque el código que alteraban se quitó (D-339). Se volvieron a correr también las del reparto de descuentos (R01 a R12), con el mismo resultado de [Pruebas_Mutacion_Descuentos_22.md](../../Descuentos/pruebas/Pruebas_Mutacion_Descuentos_22.md).
