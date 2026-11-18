# Pruebas: verificación por mutación, Ventas, ejecución 6

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: historial de descuentos al registrar la venta (paso 3) |
| **Pruebas** | `apps/ventas/tests` |
| **Fase verde** | [Pruebas_FVerde_Ventas_6.md](Pruebas_FVerde_Ventas_6.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

Las mismas 13 mutaciones de la ejecución 5 ([Pruebas_Mutacion_Ventas_5.md](Pruebas_Mutacion_Ventas_5.md)), con CP-644 agregado.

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
| H09 | el porcentaje se toma del descuento y no del item | — | Sobrevive (equivalente) |
| H10 | la cantidad se registra entera | CP-640 | Detectada |
| H11 | el nombre del producto no se copia del item | CP-637 | Detectada |
| H12 | se registran los items mostrados y no los armados de nuevo | CP-644 | Detectada |
| H13 | la entrada se guarda sin validarla | — | Sobrevive (equivalente) |

**11 de 13 detectadas; las 2 que sobreviven son equivalentes** (explicadas en la ejecución 5): el porcentaje del item siempre es el del descuento, y la validación de la entrada no rechaza nada que la base acepte.
