# Pruebas — Fase verde 49 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 4: en el alta de un producto expirable con stock, primero los lotes y después el descuento |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_47.md](Pruebas_FRoja_Inventario_47.md) |
| **Cambio previo a esta ejecución** | D-740 a D-743: ver [IMPL-140](../implementaciones/IMPL-140_lotes_del_producto_paso_4.md). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas, en el proyecto |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2763** |
| Pasaron (`.`) | **2755** (2016 sin ventas y 739 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes. Hooks de pre-commit (black, ruff y bandit), sin observaciones.

## 2. Casos

Pasaron todos los casos nuevos y cambiados de este paso:

| Documento | Casos |
|---|---|
| Pantallas de inventario | CP-100, CP-101, CP-102, CP-111 y CP-1333 a CP-1336 |
| Pantallas de descuentos | CP-427, CP-429, CP-431, CP-432 y CP-435 (con y sin el permiso de cargar lotes) |

**Interpretación.** Antes pasaban 2752. Suman los 4 casos nuevos (CP-1333 a CP-1336) y se resta 1: CP-435 (una prueba) y CP-481 (dos variantes) quedaron como una sola prueba con dos variantes.
