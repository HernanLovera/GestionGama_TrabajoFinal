# Pruebas — Fase verde 4 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: paso 2, armar y registrar la venta |
| **Pruebas** | Todas las del proyecto; detalle de CP-628 y CP-618 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_7.md](Pruebas_FRoja_Ventas_7.md) |
| **Cambio previo a esta ejecución** | <ul><li>El caso CP-628, aprobado por el autor después de la verificación por mutación 3.</li><li>En `Venta.registrar`, sin los controles del método de pago y del largo del comentario, que repetían la validación del modelo (D-339, aprobado por el autor).</li></ul> |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1635** |
| Pasaron (`.`) | **1628** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan. Cobertura total del proyecto: 99 %; de `apps/ventas/models.py`, 98 % (solo quedan sin ejecutar los `__str__`).

## 2. Casos de CP-628 y CP-618

| CP | Prueba | Resultado |
|---|---|---|
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_invalidos[-None-metodo_de_pago]` | PASÓ |
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_invalidos[Efectivo-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-comentario]` | PASÓ |
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_invalidos[Tarjeta-None-metodo_de_pago]` | PASÓ |
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_validos` | PASÓ |
| CP-628 | `TestArmarLaVenta::test_los_importes_se_redondean_hacia_arriba_en_el_medio` | PASÓ |

**Interpretación.** CP-628 pasa. Los casos de CP-618 (método de pago y comentario) siguen pasando sin los controles quitados: los errores los informa la validación del modelo, en el mismo dato, y no se registra nada. El resto del proyecto no cambió.
