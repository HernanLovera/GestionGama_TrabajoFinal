# Pruebas — Fase roja 29 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: el pedido de la notificación de las promociones a los clientes (paso 4 del plan de clientes) |
| **Pruebas** | `apps/descuentos/tests/test_pedido_notificacion.py` (CP-890 a CP-895) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-455, sección 28) |
| **Ejecución anterior** | [Pruebas_Mutacion_Descuentos_27.md](Pruebas_Mutacion_Descuentos_27.md) |
| **Corrida conjunta** | [Pruebas_FRoja_Clientes_7.md](../../Clientes/pruebas/Pruebas_FRoja_Clientes_7.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (07/11/2026). |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 6 |
| Pasan | 0 |

## 2. Por qué fallan

Las 6 fallan al preparar la prueba, porque todavía no existe el punto de contacto de clientes que simulan (`apps.clientes.servicios.notificar_promocion`), ni descuentos lo llama en ningún momento.

Todas fallan por lo que falta implementar.
