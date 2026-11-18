# Pruebas — Mutación 25 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: corrección de las pautas, después de la mutación 24 |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_25.md](Pruebas_FVerde_Ventas_25.md) |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| P01 y P18 (equivalentes) | Ya no aplican: el autor aprobó sacar esas líneas | — |
| El comprobante vencido pierde el comentario (nuevo) | **Detectado** | CP-705, paso 3 |

Con esto, de los mutantes de la corrección: **22 detectados** de los 24 originales, P01 y P18 sin código que mutar, y el nuevo del comentario detectado. No quedan huecos.
