# Pruebas — Fase verde 47 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 1: el modelo y todo lo que no es pantalla |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_45.md](Pruebas_FRoja_Inventario_45.md) |
| **Cambio previo a esta ejecución** | Los lotes del producto (D-710 a D-728): ver [IMPL-138](../implementaciones/IMPL-138_lotes_del_producto_paso_1.md). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas, en el proyecto, después de migrar la base real |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2749** |
| Pasaron (`.`) | **2741** (2002 sin ventas y 739 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes. Hooks de pre-commit (black, ruff y bandit), sin observaciones.

## 2. Casos

Pasaron todos los casos nuevos y reescritos de este paso:

| Documento | Casos |
|---|---|
| Modelo de inventario | Los 41 que pasaron del documento de descuentos (sección 25), CP-1314 a CP-1322, y los reescritos CP-103 a CP-105, CP-120 y CP-122 a CP-127 (CP-112 sigue omitida: módulo de pedidos) |
| Pantallas de inventario | CP-490 a CP-492 |
| Modelo de descuentos | CP-509, CP-510, CP-521, CP-524, CP-527, CP-528, CP-534 a CP-536, CP-1323 y CP-1324 |
| Pantallas de descuentos | CP-519 |
| Modelo de ventas | CP-728 y CP-1325 |

**Interpretación.** Antes pasaban 2733. La diferencia sale de los casos nuevos y de los que cambiaron de forma al reescribirse (por ejemplo, CP-344 a CP-346 son ahora una prueba con tres variantes y CP-1315 tiene un paso más). En las demás pruebas de ventas, clientes y pantallas solo cambió cómo se cargan los lotes; lo esperado no cambió (D-723).
