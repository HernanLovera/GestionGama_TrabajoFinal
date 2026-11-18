# Pruebas — Fase roja 45 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 1: el modelo y todo lo que no es pantalla (inventario, descuentos, ventas y reservas, clientes) |
| **Pruebas** | Todas las del proyecto; nuevas: `apps/inventario/tests/test_lotes.py` y `apps/inventario/tests/test_tareas.py` |
| **Documentos de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (D-710 a D-724, secciones 25 y 26) y [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) (D-725 a D-728) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_46.md](Pruebas_FVerde_Inventario_46.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (13/11/2026). El código del sistema no cambia. |
| **Comando** | `pytest --continue-on-collection-errors`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto |

---

## 1. Resultado

| Parte | Pasan | Fallan | Errores | Omitidas |
|---|---|---|---|---|
| Todo menos ventas | 1383 | 50 | 58 | 2 |
| Ventas | 526 | 3 | 193 | — |

Sin `--continue-on-collection-errors`, la ejecución se detiene antes de empezar: nueve archivos de pruebas importan `Lote` desde `apps.inventario.models`, que todavía no existe ahí.

## 2. Por qué fallan

| Causa | Cuántas | Qué falta |
|---|---|---|
| `'ProductoEmpaquetado' object has no attribute 'cargar_lotes'` (y las demás operaciones de lotes del producto) | 330 | Las operaciones de los lotes en el producto (D-711). |
| `cannot import name 'Lote' from 'apps.inventario.models'` | 10 archivos | El lote de inventario (D-710). |
| `Expected 'solicitar_carga_de_lotes' to have been called` | 2 | La propuesta de lotes siempre presente al fraccionar un expirable (D-716, CP-490 y CP-491). |
| CP-1148 y CP-1149 (el botón Pedidos) | 2 | Fallan siempre: el módulo de pedidos no existe. |

Las que pasan son las que no tocan lotes, y las reescritas que esperan lo mismo que el sistema ya hacía.

## 3. Casos reescritos después de esta ejecución

Al implementar aparecieron casos que esperaban la regla vieja ("un descuento dado de baja congela sus lotes") y se reescribieron con la aprobación del autor: CP-519 (pantallas de descuentos) y CP-728 (ventas). La mutación agregó CP-1325 (ventas) y un paso a CP-1315. Ver [IMPL-138](../implementaciones/IMPL-138_lotes_del_producto_paso_1.md).
