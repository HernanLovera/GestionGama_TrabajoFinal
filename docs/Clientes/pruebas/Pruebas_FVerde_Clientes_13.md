# Pruebas — Fase verde 13 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de clientes: el DNI y el teléfono demasiado largos (corrección D-678) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1279 y CP-1280 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_15.md](Pruebas_FRoja_Clientes_15.md) |
| **Cambio previo a esta ejecución** | `Cliente.clean_fields`, aprobado por el autor: ver IMPL-125. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2692** |
| Pasaron (`.`) | **2684** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149 de usuarios, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

La implementación se verificó antes en una copia: `manage.py check` sin problemas, `makemigrations --check` sin cambios (no toca la base), los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1279 (3 ejecuciones) | PASÓ |
| CP-1280 (3 ejecuciones) | PASÓ |

**Interpretación.** Antes pasaban 2678; se suman las 6 ejecuciones nuevas. Las demás pruebas de clientes siguen pasando: el cambio solo descarta el mensaje del tope cuando el formato ya falló.
