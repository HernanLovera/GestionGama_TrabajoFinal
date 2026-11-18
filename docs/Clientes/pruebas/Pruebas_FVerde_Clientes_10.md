# Pruebas — Fase verde 10 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5), después de la mutación 9 |
| **Pruebas** | Las de clientes (`apps/clientes/tests`) y las del modelo de ventas (`apps/ventas/tests/test_models.py`); detalle de CP-937 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_12.md](Pruebas_FRoja_Clientes_12.md) |
| **Cambio previo a esta ejecución** | Aprobado por el autor (08/11/2026): se sacaron de `aplicar_reserva` las dos líneas que volvían a agregar al formulario el error del alta (los mutantes equivalentes W10 y W11): la validación con los datos del momento ya lo informa. Verificado antes en una copia (las mismas pruebas y los hooks) y aplicado con respaldo del archivo. |
| **Comando** | `pytest apps/clientes/tests apps/ventas/tests/test_models.py` |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **475** |
| Pasaron | **475** |
| Fallaron | **0** |

CP-937: PASÓ. El cambio toca solo una vista de clientes, así que se corrieron las pruebas de clientes y las del modelo de ventas (la suite completa pasó en la fase verde 9).

`apps/clientes/views/clientes.py` queda al 98 %: las líneas sin ejecutar son anteriores al paso y el resguardo de `aplicar_reserva` cuando el enlace deja de valer justo después de un registro fallido.
