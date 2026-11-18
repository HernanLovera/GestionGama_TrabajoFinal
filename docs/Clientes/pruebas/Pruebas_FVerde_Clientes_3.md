# Pruebas — Fase verde 3 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la lista con la búsqueda (paso 2 del plan) |
| **Pruebas** | Todas las del proyecto; detalle de CP-850 a CP-862 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_3.md](Pruebas_FRoja_Clientes_3.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026): el permiso `clientes.ver_clientes`; la dirección `clientes/`; `FiltroClientesForm` (`apps/clientes/forms.py`); la vista `clientes` en `apps/clientes/views/clientes.py`, con `views/__init__.py` (las vistas en una carpeta, como en los otros módulos, por indicación del autor); las plantillas `clientes.html`, `partials/_tabla_clientes.html` y `partials/_respuesta_filtrado.html` (como en inventario y ventas, con el contador escrito en la pantalla y en la respuesta); `static/css/clientes.css`, y el botón Clientes del menú lateral, que ahora lleva a la pantalla y aparece solo con el permiso. Sin migraciones. |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2138** |
| Pasaron (`.`) | **2132** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan. El formulario y la vista nuevos quedan cubiertos al 100 %.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-850 a CP-862 | 28 | PASARON |

**Interpretación.** Pasan las 28 pruebas que fallaban en la fase roja. El resto del proyecto sigue pasando: antes eran 2104; se suman las 28 de la lista. Las 6 omitidas son las mismas de las ejecuciones anteriores.
