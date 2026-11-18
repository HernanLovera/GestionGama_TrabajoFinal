# Pruebas — Mutación 32 — Inventario

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Alcance** | La corrección del fraccionamiento de un producto dado de baja mientras tanto (D-911), en `ProductoEmpaquetado.fraccionar` |
| **Pruebas** | `test_models.py::TestFraccionar` y `test_vistas_fraccionar.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_50.md](Pruebas_FVerde_Inventario_50.md) |
| **Método** | 5 mutantes, en una copia del proyecto. Cada uno se aplica, se corren esas pruebas y se restaura. |

---

## 1. Resultado

**4 de 5 detectados; el que sobrevive es equivalente.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| B01 | No vuelve a controlar la baja con el producto bloqueado | CP-1632 |
| B02 | Lee la baja de la base pero se queda con la leída antes | CP-1632 |
| B03 | Otro mensaje al rechazar | CP-1632 |
| B04 | No controla la baja del paquete | CP-1632 |
| B05 | Sin el control del principio (solo queda el que va con el producto bloqueado) | Sobrevive: **equivalente** |

## 2. Observaciones

- **B05 es equivalente.** El control del principio (`if self.baja`, antes de bloquear) y el nuevo, con el producto bloqueado, rechazan con el mismo mensaje. Sin el primero, un producto que ya llega dado de baja lo rechaza el segundo, y el resultado es el mismo: no cambia nada. La única diferencia es que antes de rechazar se vencen las órdenes de Mercado Pago pasadas de plazo, cosa que cualquier operación hace igual. Ninguna prueba puede distinguirlo. **El autor decidió quitarlo** (respuesta 223, 16/11/2026): el control del principio se sacó del código, como si se aplicara el mutante, y el equivalente desaparece. Después de quitarlo pasan las 152 pruebas de fraccionar (inventario y ventas), 1 omitida; los hooks pasan.
- No hubo que cambiar ninguna prueba.
