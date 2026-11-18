# Pruebas: verificación por mutación, Ventas, ejecución 5

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: historial de descuentos al registrar la venta (paso 3) |
| **Pruebas** | `apps/ventas/tests` |
| **Fase verde** | [Pruebas_FVerde_Ventas_5.md](Pruebas_FVerde_Ventas_5.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas, se aplicó cada mutación por separado sobre `HistorialDescuento.registrar_entrada_desc` y su llamada desde `Venta.registrar`. Después de cada una se corrieron las pruebas de ventas, deteniéndose en la primera falla (`-x`). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | Primer CP que la detecta | Resultado |
|---|---|---|---|
| H01 | no se registra el historial | CP-637 | Detectada |
| H02 | se registra fuera de la transacción de la venta | CP-642 | Detectada |
| H03 | se registran solo los items sin descuento | CP-615 | Detectada |
| H04 | se registran también los items sin descuento | CP-615 | Detectada |
| H05 | el tipo es siempre "Plazo" | CP-638 | Detectada |
| H06 | el tipo es siempre "Expiración" | CP-637 | Detectada |
| H07 | la fecha es la del momento y no la de la venta | CP-637 | Detectada |
| H08 | el nombre no es el del descuento | CP-637 | Detectada |
| H09 | el porcentaje se toma del descuento y no del item | — | Sobrevive |
| H10 | la cantidad se registra entera | CP-640 | Detectada |
| H11 | el nombre del producto no se copia del item | CP-637 | Detectada |
| H12 | se registran los items mostrados y no los armados de nuevo | — | Sobrevive |
| H13 | la entrada se guarda sin validarla | — | Sobrevive |

**10 de 13 detectadas.**

## 3. Mutaciones que sobreviven

- **H09, equivalente.** El porcentaje del item se copia del descuento en la misma transacción, con el producto bloqueado: los dos valores son siempre iguales.
- **H12, hueco de pruebas.** Los items mostrados y los armados de nuevo se comparan en todos sus datos (D-334), pero el nombre del descuento no está entre ellos. Si el descuento se renombra entre que se arma y se registra la venta, la venta se registra igual y la entrada toma el nombre de los items que se usen: el nuevo con los armados de nuevo, el anterior con los mostrados. Ninguna prueba cubre ese caso. Se consulta al autor.
- **H13, equivalente.** Los datos de la entrada vienen de items ya validados y la base controla el tipo, el porcentaje, la cantidad y los largos: la validación no rechaza nada que la base acepte. Se mantiene, igual que la de los items.
