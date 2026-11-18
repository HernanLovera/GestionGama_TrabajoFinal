# Pruebas — Fase verde 10 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: pantalla de ventas (paso 6) |
| **Pruebas** | Todas las del proyecto; detalle de CP-657 a CP-681 y CP-684 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_13.md](Pruebas_FRoja_Ventas_13.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-088, D-351 a D-357): las vistas en `apps/ventas/views/` (`ventas.py` e `historial.py`), `apps/ventas/urls.py`, las plantillas de la pantalla y sus ventanas, `ventas.css` con lo propio de la pantalla, el permiso `ventas.ver_ventas`, la dirección `/ventas/` y el botón del menú. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1729** |
| Pasaron (`.`) | **1723** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura de `apps/ventas/views/` y `apps/ventas/urls.py`: 100 %.

Después de esta ejecución se quitaron de los comentarios de las vistas y las plantillas de ventas las referencias a la documentación (CU, RF), que no van en el código. Solo cambiaron comentarios: las pruebas de las pantallas y de los estilos se volvieron a ejecutar (50 pasan) y los hooks pasan.

## 2. Casos

| Sección | CP | Ejecuciones | Resultado |
|---|---|---|---|
| 1. Acceso a la pantalla | CP-657 a CP-659 | 4 | PASARON |
| 2. Pestañas y barra superior | CP-660 y CP-661 | 4 | PASARON |
| 3. Lista de ventas | CP-662 a CP-665 | 4 | PASARON |
| 4. Filtros y búsqueda | CP-666 a CP-673 | 26 | PASARON |
| 5. Ver productos de una venta | CP-674 a CP-677 | 4 | PASARON |
| 6. Historial de descuentos | CP-678 a CP-681 | 4 | PASARON |
| Hojas de estilo (documento general) | CP-684 | 2 | PASARON |

**Interpretación.** Los 48 casos pasan, y todos fallaban en la fase roja. Las 6 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto sigue pasando.
