# Pruebas — Fase roja 9 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: historial de descuentos al registrar la venta (paso 3) |
| **Pruebas** | `apps/ventas/tests/test_registro.py`, `TestHistorialDeDescuentos::test_un_descuento_renombrado_se_registra_con_su_nombre_nuevo` (CP-644) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-345) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_5.md](Pruebas_Mutacion_Ventas_5.md) |
| **Cambios en el proyecto** | Solo la prueba y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la verificación por mutación 5 sobrevivió H12: registrar el historial con los items mostrados en lugar de los armados de nuevo. Se diferencian solo si el descuento cambia de nombre entre que se arma y se registra la venta. El autor decidió que la venta se registra igual y que la entrada guarda el último nombre del descuento (D-345). CP-644 prueba ese caso.

## 2. Ejecución

La implementación ya está aplicada, así que la prueba se corrió en una copia con el código correcto y con la mutación H12.

| Código | Resultado |
|---|---|
| Correcto | CP-644 **pasa**. |
| Con la mutación H12 | CP-644 **falla**: la entrada queda con el nombre "Primavera" y no "Primavera 2026". |

La prueba detecta el hueco que dejó la mutación 5 y no falla por un error propio.
