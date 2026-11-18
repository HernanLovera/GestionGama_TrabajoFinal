# Pruebas — Fase roja 11 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: anular la venta (paso 4) |
| **Pruebas** | `apps/ventas/tests/test_registro.py`, `TestAnularLaVenta::test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos` (CP-654) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-346) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_7.md](Pruebas_Mutacion_Ventas_7.md) |
| **Cambios en el proyecto** | Solo la prueba y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la verificación por mutación 7 sobrevivió A15: si la anulación se rechaza, la venta en memoria no vuelve a sus datos. Ninguna prueba miraba el objeto, solo la base. El autor aprobó CP-654.

## 2. Ejecución

La implementación ya está aplicada, así que la prueba se corrió en una copia con el código correcto y con la mutación A15.

| Rechazo | Código correcto | Con A15 |
|---|---|---|
| Razón inválida | Pasa | **Falla** |
| Notas de 201 caracteres | Pasa | **Falla** |
| Plazo vencido | Pasa | Pasa |
| Ya anulada | Pasa | Pasa |
| Leída antes de que otro la anulara | Pasa | Pasa |

Con A15 fallan los rechazos que ocurren después de cargar en memoria los datos de la anulación (la validación de la razón y de las notas). Los otros tres se rechazan antes de cargar nada: la venta en memoria ya coincide con la base, con o sin la mutación, y se mantienen como protección.

La prueba detecta el hueco que dejó la mutación 7 y no falla por un error propio.
