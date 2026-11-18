# Pruebas — Mutación 8 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la notificación de las promociones, después de cerrar los huecos de la mutación 7 |
| **Código mutado** | `apps/descuentos/models.py`, `apps/descuentos/tasks.py`, `apps/clientes/servicios.py`, `apps/clientes/tasks.py` y el asunto del correo de registro en `apps/clientes/views/clientes.py` |
| **Pruebas** | Todas las de `apps/clientes/tests` y `apps/descuentos/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_8.md](Pruebas_FVerde_Clientes_8.md) |
| **Método** | Los mismos mutantes de la mutación 7 de clientes y de la mutación 28 de descuentos, otra vez todos. Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **32** (11 de descuentos y 21 de clientes) |
| Detectados | **29** |
| Sobreviven | **3**, los tres equivalentes |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| D01 a D11 (cuándo descuentos pide la notificación) | Detectados | CP-890 a CP-895, como en la mutación 28 de descuentos |
| C01 el envío se pide antes de confirmar | Detectado | CP-896 |
| C02 envía aunque el descuento ya no se aplique | Detectado | CP-903 |
| C03 también a los clientes dados de baja | Detectado | CP-897 |
| C04 sin clientes anuncia igual | Detectado | CP-902 |
| C05 los precios sin separador de miles | Detectado | CP-897 |
| **C06 por kilo según la medición, sin mirar el tipo** | **Detectado** (antes sobrevivía) | **CP-899, paso 3** |
| C07 la fecha límite sin el año siguiente | Detectado | CP-900 |
| **C08 incluye los productos dados de baja** | **Detectado** (antes sobrevivía) | **CP-897** |
| C09 los productos sin orden | Sobrevive | — |
| C10 los lotes sin orden | Sobrevive | — |
| C11 sin el singular de una unidad | Detectado | CP-899 |
| C12 la base guarda el código | Detectado | CP-901 |
| C13 el envío no queda registrado como enviado | Detectado | CP-901 |
| C14 un correo que falla corta el envío | Detectado | CP-905 |
| C15 no avisa al gerente | Detectado | CP-905 |
| C16 avisa al gerente aunque no haya uno | Sobrevive | — |
| C17 la falla del correo al gerente corta el envío | Detectado | CP-906 |
| C18 la notificación no es solo para el gerente | Detectado | CP-905 |
| C19 el anuncio cuenta también a los no notificados | Detectado | CP-905 |
| C20 otro asunto de la promoción | Detectado | CP-897 |
| V01 el correo de registro con el asunto anterior | Detectado | CP-870 |

## 2. Los mutantes que sobreviven

Son los tres equivalentes de la mutación 7. No hay huecos.

| Mutante | Análisis |
|---|---|
| C09 los productos sin orden | **Equivalente:** los productos ya se ordenan por nombre por defecto. |
| C10 los lotes sin orden | **Equivalente:** los lotes ya se ordenan por fecha de vencimiento por defecto. |
| C16 avisa al gerente aunque no haya uno | **Equivalente:** el intento falla dentro del mismo control que atrapa la falla del correo, y el envío termina igual, con sus anuncios. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m8/`).
