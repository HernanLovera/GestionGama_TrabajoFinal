# Pruebas — Fase verde 22 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: cancelar una reserva (paso 10a) |
| **Pruebas** | Todas las del proyecto; detalle de CP-781 y CP-792 a CP-804 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_31.md](Pruebas_FRoja_Ventas_31.md) |
| **Cambio previo a esta ejecución** | Implementación aprobada por el autor (06/11/2026) y aplicada al proyecto: `Reserva.cancelar`, el permiso `ventas.cancelar_reserva`, las vistas de la cancelación (`views/reservas.py`), sus dos direcciones, la división de `_detalle_reserva.html` (`_modal_productos_reserva.html` y `_modal_cancelar_reserva.html`), el botón &quot;Cancelar reserva&quot; y los mensajes en la pestaña de reservas (repetidos, por decisión del autor). Sin migraciones. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1978** |
| Pasaron (`.`) | **1972** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Cobertura de `apps/ventas/views/reservas.py` y `apps/ventas/views/ventas.py`: **100 %**. En `apps/ventas/models.py`, `Reserva.cancelar` está cubierto entero; las líneas sin cubrir son las mismas de antes (una de ellas, `Reserva.__str__`).

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-792 a CP-796 (modelo, sección 19) | 8 | PASARON |
| CP-797 a CP-804 (pantallas, sección 12) | 18 | PASARON |
| CP-781 (ajustado) | 1 | PASÓ |

**Interpretación.** Todos los casos del paso 10a pasan, y el resto del proyecto sigue pasando: antes eran 1946; se suman las 26 pruebas nuevas (CP-781 ya existía). Las 6 omitidas son las mismas de las ejecuciones anteriores.

Antes de aplicar, la implementación se verificó en una copia: la suite completa (1972 pasan), `manage.py check`, `makemigrations --check` (sin cambios) y los hooks de pre-commit (black, ruff y bandit). Black solo partió dos líneas largas de `test_vistas_cancelar_reserva.py`, sin cambiar la lógica.
