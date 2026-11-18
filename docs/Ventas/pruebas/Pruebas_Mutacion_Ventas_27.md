# Pruebas — Mutación 27 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: la cancelación automática de las reservas (paso 10b), después de cerrar los huecos de la mutación 26 |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_27.md](Pruebas_FVerde_Ventas_27.md) |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| I02 la venta de un fraccionado no revisa | **Detectado** (antes sobrevivía) | CP-963 |
| D03 quitar los lotes vencidos no revisa | **Detectado** (antes sobrevivía) | CP-964 |

Con esto, los 28 mutantes del paso 10b se detectan. No quedan huecos.
