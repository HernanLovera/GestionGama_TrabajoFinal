# Pruebas — Mutación 11 — Clientes

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de clientes: solo vale el último enlace de cada promoción (corrección D-582) |
| **Pruebas** | `apps/clientes/tests/test_alta_reserva.py` y `apps/clientes/tests/test_reserva_cliente.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_12.md](Pruebas_FVerde_Clientes_12.md) |
| **Método** | 8 mutantes en el control del reemplazo, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**8 de 8 detectados.**

| Mutante | Cambio | Resultado | Prueba que lo detecta |
|---|---|---|---|
| L01 | Sin el control del reemplazo | Detectado | CP-1136 |
| L02 | Solo reemplazan los enlaces cuyo correo salió | Detectado | CP-1136 (paso 4) |
| L03 | Cualquier enlace posterior del cliente, de cualquier promoción | Detectado | CP-931 (el cliente tiene enlaces de dos promociones) |
| L04 | Cualquier enlace posterior de la promoción, de cualquier cliente | Detectado | CP-1136 (paso 3) |
| L05 | Los enlaces anteriores en lugar de los posteriores | Detectado | CP-1136 |
| L06 | El control del reemplazo después del vencimiento | Detectado | CP-1137 (paso 1) |
| L07 | El control del reemplazo antes del enlace usado | Detectado | CP-1137 (paso 2) |
| L08 | El mismo enlace cuenta como posterior | Detectado | CP-930 |

El mutante L06 se armó mal la primera vez (dejaba el control en el mismo lugar y no cambiaba nada); corregido, se detecta.

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_d582_*.txt`).
