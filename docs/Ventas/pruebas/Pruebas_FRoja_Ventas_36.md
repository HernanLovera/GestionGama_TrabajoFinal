# Pruebas — Fase roja 36 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: la cancelación automática de las reservas (paso 10b), los huecos de la mutación 26 |
| **Pruebas** | `apps/ventas/tests/test_cancelacion_automatica.py`: CP-963 y CP-964 |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (CP-963 y CP-964) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_26.md](Pruebas_Mutacion_Ventas_26.md) |
| **Cambios en el proyecto** | Los casos y sus pruebas, aprobados por el autor (08/11/2026). |

---

## 1. Qué se agregó

- **CP-963:** la venta de un producto fraccionado (cemento suelto) que termina el lote de una reserva.
- **CP-964:** si la tarea diaria no corrió, los lotes vencidos que se quitan al armar una venta cancelan las reservas obsoletas. Al escribirlo se corrigió el resultado propuesto: RVA-00000001 también se cancela (su plazo terminó el 11/11), porque la revisión mira todas las reservas pendientes.

## 2. Ejecución

La implementación ya estaba aplicada, así que la fase roja se hizo en una copia, con los mutantes que habían sobrevivido:

| Mutante | Prueba que falla |
|---|---|
| I02 la venta de un fraccionado no revisa | CP-963: RVA-00000005 sigue pendiente. |
| D03 quitar los lotes vencidos no revisa | CP-964: ninguna reserva se cancela. |

Con la implementación, las dos pasan. Black acepta las pruebas.
