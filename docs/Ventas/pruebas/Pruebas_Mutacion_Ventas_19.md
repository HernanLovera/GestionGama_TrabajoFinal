# Pruebas — Mutación 19 — Ventas

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9), huecos de la mutación 18 |
| **Código mutado** | El mismo de la [mutación 18](Pruebas_Mutacion_Ventas_18.md) |
| **Pruebas** | `apps/ventas/tests/test_vistas_anular.py` (con CP-761 ajustado y el paso 4 de CP-771), `test_vistas_detalle.py`, `test_vistas_ventas.py` y `TestAnularLaVenta` de `test_registro.py` |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_26.md](Pruebas_FRoja_Ventas_26.md) |
| **Método** | El mismo catálogo de la mutación 18, en tres copias con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **55** |
| Detectados | **54** |
| Sobreviven | **1** (equivalente) |

## 2. Los mutantes que sobrevivían en la mutación 18

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| V12 volver muestra lo enviado y no lo validado | Detectado | CP-771 (paso 4) |
| T04 el detalle no ocupa la columna nueva | Detectado | CP-761 |
| A03 Seleccionar no está elegido de entrada | Sobrevive | Equivalente: si ninguna opción está marcada, el navegador muestra la primera, que es "Seleccionar…". |

Los otros 52 se detectan con las mismas pruebas que en la mutación 18.

**Revisión a mano.** Las pruebas no ejecutan JavaScript, así que este cambio de `ventas.html` se revisa a mano: un clic en cualquier botón de la fila (los productos o anular) no despliega la fila.

Al terminar, las tres copias quedaron iguales al proyecto.
