# Pruebas — Fase verde 11 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: pantalla de ventas (paso 6) |
| **Pruebas** | Todas las del proyecto; detalle de CP-664 y CP-678 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_14.md](Pruebas_FRoja_Ventas_14.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código de la pantalla: se ajustaron las pruebas de CP-664 y CP-678, y se quitaron tres referencias a la documentación en comentarios de `templates/base.html` y `descuentos.html`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1729** |
| Pasaron (`.`) | **1723** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Prueba | Resultado |
|---|---|---|
| CP-664 | `TestListaVentas::test_paginacion_y_total` | PASÓ |
| CP-678 | `TestHistorialDeDescuentos::test_muestra_todas_las_entradas` | PASÓ |

**Interpretación.** Las dos pruebas ajustadas pasan y el resto del proyecto sigue pasando.
