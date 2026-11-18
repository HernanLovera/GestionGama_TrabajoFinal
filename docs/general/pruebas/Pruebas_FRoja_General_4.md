# Pruebas — Fase roja 4 (TDD) — General

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Alcance** | Los comandos de datos de ejemplo: `poblar_inventario` con los artículos de `apps/inventario/management/articulos_ferreteria.md`, `poblar_descuentos` con 30 descuentos y el comando nuevo `poblar_roles` |
| **Pruebas** | Todas las del proyecto; cambian `apps/descuentos/tests/test_comandos.py` (CP-532 a CP-534) y la cantidad de artículos que cargan CP-549 y CP-1321; nueva: `apps/roles/tests/test_comandos.py` (CP-1376) |
| **Documentos de pruebas** | [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) (D-757, D-758), [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (CP-1321) y [PRUEBAS_roles_modelos.md](../../Roles/pruebas/PRUEBAS_roles_modelos.md) (D-759) |
| **Ejecución anterior** | [Pruebas_FRoja_General_3.md](Pruebas_FRoja_General_3.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (13/11/2026). El código del sistema no cambia. |
| **Comando** | `pytest`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto |

---

## 1. Resultado

| Parte | Pasan | Fallan | Errores | Omitidas |
|---|---|---|---|---|
| Todo menos ventas | 2056 | 6 | 0 | 6 |
| Ventas | 739 | 0 | 0 | — |

## 2. Por qué fallan

| Causa | Cuántas | Qué falta |
|---|---|---|
| `poblar_inventario` todavía carga su catálogo inventado, no los artículos del archivo | 1 (CP-532) | La carga del catálogo de artículos (D-757). |
| `poblar_descuentos` carga 6 descuentos por plazo, no 15 | 2 (CP-533; CP-534, que cuenta 30 en total) | Los 30 descuentos (D-758). |
| No existe el comando `poblar_roles` | 1 (CP-1376) | Los roles de ejemplo (D-759). |
| CP-1148 y CP-1149 (el botón Pedidos) | 2 | Fallan siempre: el módulo de pedidos no existe. |

CP-1321 (un solo producto con unidades por cargar) cambió después, a pedido del autor, cuando la implementación ya estaba en la copia.
