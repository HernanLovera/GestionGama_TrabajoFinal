# Pruebas: verificación por mutación, Ventas, ejecución 15

| | |
|---|---|
| **Fecha** | 29/10/2026 |
| **Módulo** | Gestión de ventas: el cobro con Mercado Pago con la pasarela simulada (paso 8) |
| **Pruebas** | Las mismas de la ejecución 14, con CP-742 ajustado y CP-759 y CP-760 agregados |
| **Fase verde** | [Pruebas_FVerde_Ventas_15.md](Pruebas_FVerde_Ventas_15.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre copias. |

---

## 1. Método

Las mismas 105 mutaciones de la ejecución 14 ([Pruebas_Mutacion_Ventas_14.md](Pruebas_Mutacion_Ventas_14.md)). Se volvieron a correr las ocho que sobrevivían. Las 97 ya detectadas siguen detectadas: desde la ejecución 14 las pruebas solo se agregaron (CP-759, CP-760) o se hicieron más estrictas (CP-742), sin quitar ningún control.

## 2. Resultado

| Mutación | Cambio | Resultado |
|---|---|---|
| 97 mutaciones | Las detectadas en la ejecución 14 | Detectadas, por los mismos CP |
| O06 | El comentario vacío de la orden se guarda vacío | **Detectada por CP-759** |
| O19 | `terminar` no bloquea los productos | **Detectada por CP-760** |
| R04 | La ventana del cobro muestra los descuentos en 0 | **Detectada por CP-742** |
| T04 | La consulta del estado no envía la clave | **Detectada por CP-742** |
| T06 | El recuadro del QR sin el total | **Detectada por CP-742** |
| T08 | &quot;Simular pago aprobado&quot; envía rechazado | **Detectada por CP-742** |
| T09 | &quot;Cancelar el cobro&quot; no envía la clave | **Detectada por CP-742** |
| O22 | `terminar` guarda el producto con el ajuste de lotes | Sobrevive: **equivalente** (con el stock en aumento, `save()` no toca los lotes) |

**104 de 105 detectadas; la restante es equivalente.**

Los caminos que cubren CP-742, CP-759 y CP-760 se verificaron rompiéndolos uno por uno en la fase roja 18 ([Pruebas_FRoja_Ventas_18.md](Pruebas_FRoja_Ventas_18.md)).
