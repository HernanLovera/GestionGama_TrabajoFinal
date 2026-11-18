# Pruebas — Fase verde 26 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: lo enviado se controla con formularios (corrección de las pautas) |
| **Pruebas** | Todas las del proyecto; detalle de CP-810 a CP-815 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_27.md](Pruebas_FRoja_Descuentos_27.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026): los formularios `FiltroDescuentosForm`, `BuscarProductoForm`, `AgregarProductoPlazoForm`, `QuitarLoteForm` y `CargaDeLotesForm`; los métodos `productos_elegidos()` y `datos_validados()` de `DescPorPlazoForm` y `filtros()` de `FiltroDescuentosForm`; las funciones `productos_elegidos` y `unidades_por_cargar`, que pasaron de las vistas a `forms.py`; y las vistas de la lista, del alta y la modificación por plazo, de la modificación por expiración y de los lotes, que usan solo los datos validados. Sin migraciones. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2000** |
| Pasaron (`.`) | **1994** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan (black solo juntó en una línea la firma de una prueba). Las vistas de descuentos quedan con todo lo nuevo cubierto; las líneas sin ejecutar de `forms.py` son los métodos `agregar_errores` que ya existían.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-810 a CP-815 (sección 21) | 14 | PASARON |

**Interpretación.** Los casos nuevos pasan: los 13 que fallaban en la fase roja y CP-815, que ya pasaba. El resto del proyecto sigue pasando, también los casos que verifican lo que las pantallas ya hacían (D-413): antes eran 1980; se suman las 14 pruebas de la sección 21. Las 6 omitidas son las mismas de las ejecuciones anteriores.
