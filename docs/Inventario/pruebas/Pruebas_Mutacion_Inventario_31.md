# Pruebas — Mutación 31 — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 4 (D-740 a D-743) |
| **Pruebas** | Las del alta de producto, el alta automática y manual del descuento por expiración, fraccionar y la ventana de los lotes |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_49.md](Pruebas_FVerde_Inventario_49.md) |
| **Método** | 10 mutantes del código del paso 4, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura |

---

## 1. Resultado

**10 de 10 detectados.** No hubo huecos que cerrar.

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| A01 | La carga de los lotes no anota la ventana del descuento como lo que sigue | CP-100 |
| A02 | El alta no pide la carga de los lotes | CP-100 |
| A03 | El descuento antes que los lotes | CP-100 |
| A04 | El aviso de la falla de la carga sin el producto | CP-1335 |
| A05 | La falla de la carga corta el alta (no sigue al descuento) | CP-1335 |
| A06 | La falla del descuento corta la carga de los lotes | CP-102 |
| A07 | El aviso de la falla del descuento sin su texto | CP-102 |
| A08 | Un producto no expirable también pide la carga y el descuento | CP-188 |
| E01 | El alta automática del descuento vuelve a pedir los lotes | CP-427 |
| E02 | El alta manual del descuento no pide los lotes que faltan | CP-441 |
