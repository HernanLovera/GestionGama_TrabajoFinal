# Pruebas — Fase verde 30 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de descuentos: las pruebas de caja blanca (D-914) y un descuento o un producto dado de baja mientras tanto (D-915) |
| **Pruebas** | Descuentos, ventas, inventario y comun completos, y de clientes `test_notificacion_promociones.py`, `test_alta_reserva.py`, `test_reserva_cliente.py` y `test_models.py` (los que usan descuentos); detalle de CP-1636 a CP-1649 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_31.md](Pruebas_FRoja_Descuentos_31.md) |
| **Cambios en el proyecto** | `apps/descuentos/models.py` y `apps/descuentos/forms.py`, aprobados por el autor (respuesta 235, 16/11/2026). Ver [IMPL-160](../implementaciones/IMPL-160_caja_blanca_y_descuento_dado_de_baja.md). |

---

## 1. Resumen

**2318 pasan, 5 omitidas, ninguna falla.** Los hooks de pre-commit pasan sobre los dos archivos.

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1636 | 3 (modificar, activar, desactivar) | PASARON |
| CP-1637 | 1 | PASÓ |
| CP-1638 | 2 (plazo, expiración) | PASARON |
| CP-1639 | 1 | PASÓ |
| CP-1640 | 1 | PASÓ |
| CP-1641 | 1 | PASÓ |
| CP-1642 | 1 | PASÓ |
| CP-1643 | 2 (activar, desactivar) | PASARON |
| CP-1644 a CP-1649 | 6 | PASARON |

## 2. Observaciones

- En la primera corrida, en la copia, CP-1641 y CP-1642 fallaban con un error interno: la vista recibía bien el rechazo del modelo, pero los formularios de modificación solo sabían poner errores de un campo, y &quot;El descuento está dado de baja.&quot; es general. Antes de la corrección ese error nunca llegaba a la vista. Se corrigió en los dos formularios, con el resto del código (ver IMPL-160).
- No hubo que cambiar ninguna prueba.
