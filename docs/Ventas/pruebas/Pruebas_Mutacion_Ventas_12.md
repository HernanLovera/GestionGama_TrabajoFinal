# Pruebas: verificación por mutación, Ventas, ejecución 12

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: registrar una venta en efectivo (paso 7) |
| **Pruebas** | `apps/ventas/tests/test_registro.py::TestClaveDeCobro`, `test_vistas_registro.py` y `test_vistas_ventas.py` |
| **Fase verde** | [Pruebas_FVerde_Ventas_12.md](Pruebas_FVerde_Ventas_12.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas, se aplicó cada mutación por separado sobre la clave de cobro de `Venta.registrar`, las vistas del registro y sus plantillas. Después de cada una se corrieron las pruebas indicadas, deteniéndose en la primera falla (`-x`). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Cambio | Primer CP que la detecta | Resultado |
|---|---|---|---|
| K01 | no se busca la venta con la clave | CP-686 | Detectada |
| K02 | la venta con la clave se busca antes del bloqueo | CP-688 | Detectada |
| K03 | la clave recibida no se guarda | CP-685 | Detectada |
| K04 | sin clave no se genera una | CP-685 | Detectada |
| R01 | agregar no controla el permiso | CP-690 | Detectada |
| R02 | lo cargado no controla renglones incompletos | CP-697 | Detectada |
| R03 | no se controla lo que se agrega, solo | CP-695 | Detectada |
| R04 | agregar reemplaza en vez de sumar | CP-693 | Detectada |
| R05 | quitar no quita | CP-696 | Detectada |
| R06 | se acepta Mercado Pago | CP-698 | Detectada |
| R07 | se aceptan comentarios de 201 caracteres | CP-698 | Detectada |
| R08 | no se controla que haya productos | CP-698 | Detectada |
| R09 | no se exige la casilla del cobro | CP-701 | Detectada |
| R10 | el comprobante no vence | CP-705 | Detectada |
| R11 | la vista no reconoce el cobro ya registrado | CP-706 | Detectada |
| R12 | la venta cambiada vuelve a la carga | CP-703 | Detectada |
| R13 | el anuncio sin el método de pago | CP-702 | Detectada |
| R14 | el mensaje de éxito sin el código | CP-702 | Detectada |
| T01 | Mercado Pago se puede elegir | CP-691 | Detectada |
| T02 | cancelar sin productos pide al servidor | CP-707 | Detectada |
| T03 | el botón del cobro empieza habilitado | — | Sobrevive |
| T04 | la cantidad no vuelve a 1 | CP-692 | Detectada |
| T05 | el botón &quot;Registrar venta&quot; sin controlar el permiso | CP-689 | Detectada |

**22 de 23 detectadas.**

## 3. Mutación que sobrevive

**T03, error de la prueba.** CP-699 verifica que el botón para confirmar el cobro esté deshabilitado buscando la palabra `disabled` en el botón, pero el botón también tiene el atributo `hx-disabled-elt` (que lo deshabilita apenas se hace clic), que contiene esa palabra. Sin el atributo `disabled`, la prueba pasa igual. Se consulta al autor el ajuste de la prueba, que debe buscar el atributo `disabled` y no la palabra.
