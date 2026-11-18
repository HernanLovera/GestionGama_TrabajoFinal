# Pruebas — Fase verde 43 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de inventario: lo enviado se controla con formularios (corrección de las pautas) |
| **Pruebas** | Todas las del proyecto; detalle de CP-817 a CP-824 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_42.md](Pruebas_FRoja_Inventario_42.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026): el formulario `FiltroInventarioForm` (con `clean_campo`, `clean` y `filtros()`) y la función `datos_ocultos` en `forms.py`; la vista de la lista usa los filtros validados y arma con ellos los enlaces de las páginas (se quitan `leer_filtros`, `leer_categorias`, `buscar_categoria` y `querystring_sin_pagina`); las confirmaciones del alta, la modificación y el umbral llevan los datos validados, y &quot;Cancelar&quot; valida en el alta, la modificación, el umbral, el fraccionado y la fórmula. Sin migraciones. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2040** |
| Pasaron (`.`) | **2034** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan (black solo reacomodó una línea de la vista de la lista). Lo nuevo queda cubierto; las líneas sin ejecutar de `forms.py` y de las vistas ya existían.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-817 a CP-824 (sección 23) | 35 | PASARON |

**Interpretación.** Los casos nuevos pasan: los 27 que fallaban en la fase roja y los 8 que ya pasaban. El resto del proyecto sigue pasando, también los casos que verifican lo que las pantallas ya hacían (D-418): antes eran 1999; se suman las 35 pruebas de la sección 23. Las 6 omitidas son las mismas de las ejecuciones anteriores.
