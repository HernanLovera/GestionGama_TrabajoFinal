# Pruebas — Fase verde 3 (TDD) — General

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Alcance** | Hojas de estilo de las pantallas |
| **Pruebas** | Todas las del proyecto; detalle de CP-682 y CP-683 |
| **Ejecución anterior** | [Pruebas_FRoja_General_3.md](Pruebas_FRoja_General_3.md) |
| **Cambio previo a esta ejecución** | La corrección aprobada por el autor (IMPL-087, D-358): `static/css/pantallas.css` con las reglas que comparten las pantallas, `inventario.css` y `descuentos.css` con lo propio de cada una, `base.html` carga `pantallas.css` y `descuentos.html` deja de cargar `inventario.css`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1727** |
| Pasaron (`.`) | **1675** |
| Fallaron (`F`) | **46**, todos de las pruebas del paso 6 de ventas (ver abajo) |
| Omitidas (`s`) | **6** |

Las 46 que fallan son las de la pantalla de ventas (`test_vistas_ventas.py`, `test_vistas_detalle.py` y `test_vistas_historial.py`), escritas y aprobadas antes de esta corrección: siguen en su fase roja ([Pruebas_FRoja_Ventas_13.md](../../Ventas/pruebas/Pruebas_FRoja_Ventas_13.md)) hasta implementar esa pantalla. Ninguna otra prueba falla.

Además: los hooks de pre-commit pasan y `manage.py check` no informa problemas. Las 192 reglas originales quedan exactamente una vez entre las tres hojas, con el mismo contenido, y ninguna cambia de prioridad (comprobado al separarlas).

## 2. Casos

| CP | Prueba | Resultado |
|---|---|---|
| CP-682 | `TestHojasDeEstilo::test_la_pantalla_de_inventario_carga_solo_sus_estilos` | PASÓ |
| CP-683 | `TestHojasDeEstilo::test_la_pantalla_de_descuentos_carga_solo_sus_estilos` | PASÓ |

**Interpretación.** Los 2 casos pasan, y los 2 fallaban en la fase roja.
