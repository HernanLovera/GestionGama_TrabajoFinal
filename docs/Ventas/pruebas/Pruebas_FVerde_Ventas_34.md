# Pruebas — Fase verde 34 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de ventas: la reserva pasiva, paso 1 (las unidades reservadas y el vencimiento de las reservas) |
| **Pruebas** | `apps/ventas/tests/test_cancelacion_automatica.py`, sección 25 (CP-1660 a CP-1668) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-928 a D-935, sección 25) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_40.md](Pruebas_FRoja_Ventas_40.md) |
| **Implementación** | [IMPL-161](../implementaciones/IMPL-161_reserva_pasiva_paso1.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (respuestas 310 y 311, 17/11/2026). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa: **3303 pasan, 0 fallan, 7 omitidas** (las mismas que antes). Los hooks de pre-commit pasan sobre los archivos que cambian; no hay migraciones pendientes.

## 2. Lo que cambió desde la fase roja

- Las 10 pruebas nuevas pasan.
- **CP-1667:** al implementar, en la copia, falló por el resultado esperado, no por el sistema. Al confirmar RVA-00000003 se registra una venta de LAT004 que revisa las reservas (D-497), y el plazo Verano ya terminó el 12/11: esa misma confirmación cancela RVA-00000001 por el descuento, y la cancelación por vencimiento la encuentra anulada y solo cancela RVA-00000002. Se corrigió el resultado esperado (y se sumó D-497 a sus referencias), sin cambiar los datos de prueba (respuesta 311).
