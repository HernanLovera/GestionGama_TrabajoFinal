# Pruebas — Fase roja 47 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 4: en el alta de un producto expirable con stock, primero la carga obligatoria de los lotes y después el descuento |
| **Pruebas** | Todas las del proyecto; cambian la sección 11.1 de `apps/inventario/tests/test_vistas_alta_producto.py` (CP-100 a CP-102, CP-111 y los nuevos CP-1333 a CP-1336) y `apps/descuentos/tests/test_vistas_alta_expiracion.py` (CP-427, CP-429, CP-431, CP-432 y CP-435, que incluye el antiguo CP-481) |
| **Documentos de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (D-740 a D-742) y [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md) (D-743) |
| **Ejecución anterior** | [Pruebas_Mutacion_Inventario_30.md](Pruebas_Mutacion_Inventario_30.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (13/11/2026). El código del sistema no cambia. |
| **Comando** | `pytest`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto |

---

## 1. Resultado

| Parte | Pasan | Fallan | Errores | Omitidas |
|---|---|---|---|---|
| Todo menos ventas | 2002 | 16 | 0 | 6 |
| Ventas | 739 | 0 | 0 | — |

## 2. Por qué fallan

| Causa | Cuántas | Qué falta |
|---|---|---|
| El alta de un expirable con stock lleva a la ventana del descuento en lugar de la carga de los lotes | 6 (CP-100 ×2, CP-102, CP-111, CP-1334, CP-1335) | La carga de los lotes antes del descuento, y el aviso si falla su pedido (D-740, D-741). |
| Creado el descuento en el alta automática, la respuesta lleva a la carga de los lotes | 8 (CP-427, CP-429 ×4, CP-431, CP-432, CP-435 con el permiso) | Que el alta automática ya no pida los lotes (D-743). |
| CP-1148 y CP-1149 (el botón Pedidos) | 2 | Fallan siempre: el módulo de pedidos no existe. |

Pasan ya, porque el sistema hace hoy lo que esperan: CP-101 (no expirable, expirable sin stock y alta fallida), CP-1333 (sin el permiso de cargar lotes se iba directo al descuento), CP-1336 (sin stock, directo al descuento) y CP-435 sin el permiso de cargar lotes.
