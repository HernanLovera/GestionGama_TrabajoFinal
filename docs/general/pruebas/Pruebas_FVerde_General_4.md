# Pruebas — Fase verde 4 (TDD) — General

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Alcance** | Los comandos de datos de ejemplo (D-757 a D-759) |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FRoja_General_4.md](Pruebas_FRoja_General_4.md) |
| **Cambio previo a esta ejecución** | Ver [IMPL-144](../implementaciones/IMPL-144_datos_de_ejemplo_y_base_limpia.md). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas, en el proyecto |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2807** |
| Pasaron (`.`) | **2799** (2060 sin ventas y 739 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes (no hay migración). Hooks de pre-commit (black, ruff y bandit), sin observaciones. Después de cerrar los huecos de la mutación (los pasos 3 y 4 de CP-532), la suite se volvió a correr en el proyecto (ver IMPL-144).

## 2. Casos

Pasaron CP-532 a CP-534, CP-549, CP-1321 y CP-1376.

**Interpretación.** Antes pasaban 2798. Suma 1: la prueba nueva de CP-1376.
