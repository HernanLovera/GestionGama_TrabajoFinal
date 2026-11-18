# Pruebas — Mutación 7 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la notificación de las promociones (paso 4 del plan, D-454 a D-464) |
| **Código mutado** | `apps/clientes/servicios.py`, `apps/clientes/tasks.py` y el asunto del correo de registro en `apps/clientes/views/clientes.py` |
| **Pruebas** | Todas las de `apps/clientes/tests` y `apps/descuentos/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_7.md](Pruebas_FVerde_Clientes_7.md) |
| **Corrida conjunta** | [Pruebas_Mutacion_Descuentos_28.md](../../Descuentos/pruebas/Pruebas_Mutacion_Descuentos_28.md) (los 11 mutantes de descuentos, todos detectados) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **21** |
| Detectados | **16** |
| Sobreviven | **5** (3 equivalentes) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| C01 el envío se pide antes de confirmar | Detectado | CP-896 |
| C02 envía aunque el descuento ya no se aplique | Detectado | CP-903 |
| C03 también a los clientes dados de baja | Detectado | CP-897 |
| C04 sin clientes anuncia igual | Detectado | CP-902 |
| C05 los precios sin separador de miles | Detectado | CP-897 |
| C06 por kilo según la medición, sin mirar el tipo | Sobrevive | — |
| C07 la fecha límite sin el año siguiente | Detectado | CP-900 |
| C08 incluye los productos dados de baja | Sobrevive | — |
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

El mutante C07 se corrió dos veces: en la primera, borrar la línea dejaba el `if` sin cuerpo y el archivo no cargaba; se corrigió para que sume 0 en lugar de 1, y CP-900 lo detecta.

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| C09 los productos sin orden | Los productos del plazo no se ordenan en la consulta. | **Equivalente:** los productos ya se ordenan por nombre por defecto. |
| C10 los lotes sin orden | Los lotes de la anticipación no se ordenan. | **Equivalente:** los lotes ya se ordenan por fecha de vencimiento por defecto. |
| C16 avisa al gerente aunque no haya uno | Sin gerente activo, intenta enviarle el correo igual. | **Equivalente:** el intento falla dentro del mismo control que atrapa la falla del correo, y el envío termina igual, con sus anuncios. |
| C06 por kilo según la medición, sin mirar el tipo | Un empaquetado medido por peso (por ejemplo, la bolsa de cemento de 25 kg, que se vende por bolsa) mostraría el precio "el kg". | **Hueco.** Ningún caso notifica la promoción de un empaquetado medido por peso. |
| C08 incluye los productos dados de baja | El correo de un plazo lista también los productos dados de baja. | **Hueco.** Ningún caso tiene un producto dado de baja en un plazo vigente. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m7/`).
