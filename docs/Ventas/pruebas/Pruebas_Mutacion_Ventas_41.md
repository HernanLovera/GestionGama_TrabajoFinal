# Pruebas — Mutación 41 — Ventas

| | |
|---|---|
| **Fecha** | 28/11/2026 |
| **Módulo** | Gestión de ventas (con notificaciones y auditoría): Mercado Pago real (D-1316 a D-1329) |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_40.md](Pruebas_FVerde_Ventas_40.md) |
| **Pruebas corridas por mutante** | `test_mercadopago.py`, `test_vistas_mercadopago.py`, `test_auditoria.py::TestElPagoSinRegistrar`, `apps/notificaciones/tests/test_destinatarios.py` y `apps/auditoria/tests/test_cobertura.py` (la base de prueba se crea de nuevo en el mutante de la migración) |

---

## 1. Resultado

**44 de 44 detectados**, después de reforzar la prueba de CP-2309 (respuesta 1305 del autor). En la primera corrida, 43 de 44: sobrevivía A09.

Cada mutante cambia una regla en una copia del proyecto, se corren las pruebas y se restaura el archivo. La copia estuvo dentro de la carpeta del proyecto (excluida de git y borrada al terminar), para que la configuración leyera el `.env` del proyecto sin copiarlo.

## 2. El sobreviviente

**A09** (la venta común sin el camino que vuelve a la carga cuando Mercado Pago no crea la orden): el mensaje igual se veía, pero como error del campo de lo cargado y no como aviso de la ventana; la prueba solo controlaba que el texto apareciera. Con la respuesta 1305 (opción a), la prueba de CP-2309, paso 1, controla además que el mensaje sea el aviso de la ventana y que lo cargado no tenga errores. El caso no cambia: ya pedía el aviso. Vuelto a correr, A09 se detecta.

## 3. Detalle

| Mutante | Qué cambia | Resultado |
|---|---|---|
| C01 | La orden se crea en modo estático | detectado |
| C02 | La referencia no es la clave de cobro | detectado |
| C03 | La creación sin clave de idempotencia | detectado |
| C04 | El plazo de Mercado Pago no es el del sistema | detectado |
| C05 | Los pedidos sin tiempo máximo | detectado |
| E01 | El cliente pagando no se distingue de otro error | detectado |
| E02 | Una respuesta 401 no es un error | detectado |
| O01 | La falla al crear no cancela la orden del sistema | detectado |
| O02 | No se guardan el identificador ni el QR | detectado |
| O03 | Aprobar ignora la confirmación de Mercado Pago (vence igual) | detectado |
| O04 | Vencer no le pregunta a Mercado Pago | detectado |
| R01 | Pagada solo si el estado dice "accredited" | detectado |
| R02 | Cancelada en Mercado Pago queda "Vencida" | detectado |
| R03 | No se controla la referencia del pago | detectado |
| R04 | No se controla el monto del pago | detectado |
| R05 | La falta de stock no deja la orden "Sin registrar" | detectado |
| R06 | El detalle del anuncio sin el motivo | detectado |
| R07 | La consulta fallida no deja el identificador en el log | detectado |
| V01 | Antes de vencer no se mira si ya está pagada | detectado |
| V02 | Antes de vencer no se cancela en Mercado Pago | detectado |
| K01 | Con el cliente pagando se cancela igual | detectado |
| K02 | Sin respuesta de Mercado Pago se cancela igual | detectado |
| K03 | Sin respuesta no se pregunta si ya estaba pagada | detectado |
| A01 | La consulta de la ventana no le pregunta a Mercado Pago | detectado |
| A02 | Cancelar el cobro no cancela en Mercado Pago | detectado |
| A03 | Simular no cancela en Mercado Pago | detectado |
| A04 | El webhook no reconoce el aviso de Mercado Pago | detectado |
| A05 | La falla inesperada del aviso responde 200 | detectado |
| A06 | El aviso sin el identificador en la dirección no se lee del cuerpo | detectado |
| A07 | El aviso de la ventana sin el motivo | detectado |
| A08 | La falta de stock confirmada por Mercado Pago se anuncia además como falla del registro | detectado |
| A09 | La falla al crear no vuelve a la carga con el aviso | detectado (con la prueba reforzada) |
| B01 | La ventana de la reserva no le pregunta a Mercado Pago | detectado |
| B02 | La reserva sin registrar vuelve con el control de la reserva | detectado |
| B03 | Cancelar el cobro de la reserva no cancela en Mercado Pago | detectado |
| B04 | La falla al crear la orden de la reserva va a la ventana de aviso | detectado |
| Q01 | Sin el QR real | detectado |
| N01 | El pago sin registrar le llega solo a quien lo hizo | detectado |
| L01 | El log del pago sin registrar como alta | detectado |
| L02 | El log sin el motivo | detectado |
| M01 | El comando no busca la caja antes de crearla | detectado |
| M02 | La caja en modo no atendido | detectado |
| M03 | La sucursal sin el horario del sábado | detectado |
| D01 | La base no admite el estado "Sin registrar" | detectado |
