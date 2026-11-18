# Pruebas — Mutación 16 — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: corrección del registro, los controles pasan a formularios (D-390 a D-393) |
| **Código mutado** | `apps/ventas/forms.py`, `apps/ventas/views/registro.py`, `_modal_registrar_venta.html` y `_modal_confirmar_venta.html` |
| **Pruebas** | `apps/ventas/tests/test_vistas_registro.py` y `apps/ventas/tests/test_vistas_cobro.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_16.md](Pruebas_FVerde_Ventas_16.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura el archivo. Los 36 mutantes se repartieron en tres copias, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **36** |
| Detectados | **33** |
| Sobreviven | **3** (F02, F13, R03) |

## 2. Mutantes

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| F01 lo cargado roto no se rechaza | Detectado | CP-697 |
| F02 la cantidad no acepta la coma | **Sobrevive** | — |
| F03 NaN e Infinity se aceptan | Detectado | CP-709 |
| F04 agregar no arma el producto solo | Detectado | CP-695 (cantidad 0) |
| F05 agregar no arma con lo cargado | Detectado | CP-695 (stock) |
| F06 los errores de agregar van en la cantidad | Detectado | CP-695 |
| F07 agregar no suma el producto a lo cargado | Detectado | CP-692 |
| F08 agregar arma aunque haya errores | Detectado | CP-697 |
| F09 confirmar acepta sin productos | Detectado | CP-698 |
| F10 confirmar no arma la venta | Detectado | CP-772 |
| F11 los errores del armado van sin campo | Detectado | CP-698 |
| F12 el comentario admite 201 | Detectado | CP-698 |
| F13 el comentario pierde los espacios | **Sobrevive** | — |
| F14 el método de pago es opcional | Detectado | CP-698 |
| F15 el comprobante vence un minuto después | Detectado | CP-705 |
| F16 la casilla es opcional | Detectado | CP-701 |
| F17 la firma alterada no es rota | Detectado | CP-705 |
| R01 el rechazo del registro no se informa | Detectado | CP-773 |
| R02 el rechazo del registro se repite | Detectado | CP-712 |
| R03 lo cargado sin armar no se controla | **Sobrevive** | — |
| R04 agregar con error no muestra el formulario | Detectado | CP-695 |
| R05 quitar deja el producto | Detectado | CP-696 |
| R06 confirmar con error no muestra el formulario | Detectado | CP-698 |
| R07 la operación fallida no se informa en lo cargado | Detectado | CP-772 |
| R08 el vencido se responde como roto | Detectado | CP-705 |
| R09 la casilla sin marcar no muestra el formulario | Detectado | CP-701 |
| R10 la confirmación ignora el formulario del cobro | Detectado | CP-701 |
| R11 el rechazo del registro vuelve sin errores | Detectado | CP-773 |
| C01 los errores de lo cargado van debajo de la lista | Detectado | CP-698 |
| C02 los errores del código no se muestran | Detectado | CP-695 |
| C03 los errores de la cantidad no se muestran | Detectado | CP-709 |
| C04 los errores del método no se muestran | Detectado | CP-698 |
| C05 los errores del comentario no se muestran | Detectado | CP-698 |
| C06 el comentario no vuelve | Detectado | CP-697 |
| C07 el método elegido no vuelve | Detectado | CP-748 |
| K01 el error de la casilla no se muestra | Detectado | CP-701 |

C01 confirma la parte de CP-698 que la fase roja 21 no llegó a ejecutar: con los errores de lo cargado debajo de la lista, la prueba falla.

## 3. Mutantes que sobreviven

| Mutante | Qué muestra | Por qué no se detecta |
|---|---|---|
| F02 | La cantidad con coma decimal (&quot;2,5&quot;) se acepta. Ya la aceptaba el código anterior. | Ninguna decisión ni caso dice si la coma se acepta: las pruebas usan el punto (&quot;2.5&quot;). Es un hueco de la documentación. |
| F13 | El comentario se guarda con los espacios del principio y del final, como antes. | Ninguna decisión ni caso dice qué pasa con esos espacios. Es un detalle de la implementación sin respaldo. |
| R03 | Si al quitar un producto o al volver lo cargado ya no se puede armar (otro vendió el stock), la ventana informa el error en lo cargado. | D-392 lo pide, pero ningún caso prueba quitar o volver con lo cargado sin stock: CP-704 y CP-712 llegan con el rechazo del registro, que se informa por otro camino. Es un hueco de las pruebas. |

Las tres se presentan al autor para decidir antes de cerrar la corrección.
