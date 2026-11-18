# Pruebas — Fase verde 48 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 2: la ventana de los lotes en inventario y &quot;Ver lotes&quot; en la pantalla de inventario |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_46.md](Pruebas_FRoja_Inventario_46.md) |
| **Cambio previo a esta ejecución** | D-729 a D-739: ver [IMPL-139](../implementaciones/IMPL-139_lotes_del_producto_paso_2.md). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas, en el proyecto, después de migrar la base real |

---

## 1. Resumen

| Dato | Primera ejecución | Después de cerrar los huecos de la mutación |
|---|---|---|
| Casos ejecutados | 2758 | **2760** |
| Pasaron (`.`) | 2750 (2011 sin ventas y 739 de ventas) | **2752** (2013 sin ventas y 739 de ventas) |
| Fallaron (`F`) | 2 | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | 6 | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes. Hooks de pre-commit (black, ruff y bandit), sin observaciones.

## 2. Casos

Pasaron todos los casos nuevos, movidos y cambiados de este paso:

| Documento | Casos |
|---|---|
| Pantallas de inventario | Los 30 que pasaron del documento de descuentos (CP-449 a CP-453, CP-455 a CP-466, CP-472, CP-476 a CP-480, CP-483 a CP-489), CP-1326 a CP-1331 y CP-492 |
| Pantallas de descuentos | CP-454, y los del alta del descuento por expiración (con las direcciones de inventario) |
| Modelo de roles | CP-1332 y los permisos iniciales |

**Interpretación.** Los dos casos de más de la segunda ejecución son los pasos que la mutación sumó a CP-466 (ver la [mutación 30](Pruebas_Mutacion_Inventario_30.md)).
