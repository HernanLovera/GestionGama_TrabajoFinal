# Pruebas — Mutación 10 — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5), después de cerrar el hueco de la mutación 9 |
| **Pruebas** | Todas las de `apps/clientes/tests` y `apps/ventas/tests/test_models.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_10.md](Pruebas_FVerde_Clientes_10.md) |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| M14 no bloquea los productos | **Detectado** (antes sobrevivía) | CP-937 |
| W10 y W11 (el error del alta se vuelve a agregar) | Ya no aplican: el autor aprobó sacar esas líneas | — |

Con esto, de los 46 mutantes del paso 5: **43 detectados**, F08 equivalente (un precio mostrado "NaN" nunca es igual al actual) y W10 y W11 sin código que mutar. No quedan huecos.
