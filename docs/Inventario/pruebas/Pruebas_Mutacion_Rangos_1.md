# Pruebas — Mutación 1 — Los números fuera de rango

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Inventario, descuentos y ventas: los números fuera del tope de la base (D-699 a D-703) |
| **Pruebas** | CP-1304 a CP-1312, en los nueve archivos de la fase roja (`-k "FueraDeRango or Hasta4380"`) |
| **Ejecución anterior** | [Pruebas_FVerde_Rangos_1.md](Pruebas_FVerde_Rangos_1.md) |
| **Método** | 21 mutantes de los formularios y los modelos, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**Primera ejecución: 20 de 21 detectados. Con el hueco cerrado: 21 de 21.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| F01 | La modificación sin tope del precio de compra | CP-1305 |
| F02 | El alta sin tope del precio de compra | CP-1304 |
| F03 | El alta sin tope del contenido por paquete | CP-1304 |
| F04 | El alta sin tope del stock | CP-1304 |
| F05 | El tope del stock corrido (999.999.999) | CP-1304 |
| F06 | La ganancia sin tope | CP-1307 |
| F07 | La ventana del umbral sin tope | CP-1306 |
| F08 | El precio de la modificación con el mensaje de Django para muchas cifras | CP-1305 |
| M01 | El modelo calcula el precio de venta con el precio fuera de tope | CP-1308 |
| M02 | El precio de compra con el mensaje de Django | CP-1308 |
| M03 | El stock con el mensaje de Django | CP-1308 |
| M04 | El umbral con el mensaje de Django | CP-1308 |
| M05 | La ganancia con el mensaje de Django | CP-1308 |
| D01 | El modelo sin el tope de los días | CP-1309 |
| D02 | El tope de los días corrido (4.381) | CP-1309 |
| D03 | Los dos formularios por expiración sin el tope de los días | CP-1310 |
| V01 | La cantidad sin tope | CP-1311 |
| V02 | El tope de la cantidad corrido (acepta 1.000.000) | CP-1311 |
| V03 | Lo cargado sin tope | CP-1312 |
| V04 | La venta sin el tope del total | CP-1311 |
| V05 | El tope sobre el total con descuento, en vez del subtotal | **Sobrevivió**; con el hueco cerrado, CP-1311 |

## 2. El hueco cerrado (aprobado por el autor)

- **V05:** en el paso 2 de CP-1311, 60.000 unidades de TOR001 dan un subtotal de 134.400.000 y, con "Primavera" (20 %), un total de 107.520.000: los dos pasan el máximo, así que la prueba no distinguía si se controla el subtotal (lo que dice D-703) o el total.
- **El cambio:** la cantidad del paso 2 pasa a 50.000 (subtotal 112.000.000; total con el 20 %: 89.600.000). Solo el subtotal pasa el máximo, y la venta igual se rechaza. Se actualizó también la descripción y el paso de CP-1311.
- **Comprobación:** con el código, CP-1311 pasa; con V05, falla.

## 3. D03, cada formulario por separado

D03 quita el tope de los dos formularios a la vez. Probado aparte:

| Formulario sin el tope | Resultado |
|---|---|
| La modificación por expiración | Detectado por CP-1310 |
| El alta manual por expiración | No detectado, pero **equivalente**: el valor fuera de tope llega al modelo, que lo rechaza con el mismo mensaje y en el mismo campo, sin crear el descuento ni anunciar la operación. El alta manual no tiene una confirmación previa, así que no hay ninguna diferencia que se vea desde afuera. |
