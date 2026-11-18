# Pruebas — Fase roja 46 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 2: la ventana de los lotes en inventario, el pedido de la carga sin depender del descuento, el permiso `inventario.cargar_lotes` y &quot;Ver lotes&quot; en la pantalla de inventario |
| **Pruebas** | Todas las del proyecto; nuevas: `apps/inventario/tests/test_vistas_lotes.py` (los casos que pasan de descuentos y CP-1326 a CP-1329 y CP-1331) y `apps/inventario/tests/test_servicios.py` (CP-476 y CP-483); se quita `apps/descuentos/tests/test_vistas_lotes.py` |
| **Documentos de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (D-729 a D-738, sección 26), [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md) (D-739, CP-454) y [PRUEBAS_roles_modelos.md](../../Roles/pruebas/PRUEBAS_roles_modelos.md) (CP-1332) |
| **Ejecución anterior** | [Pruebas_Mutacion_Inventario_29.md](Pruebas_Mutacion_Inventario_29.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (13/11/2026). El código del sistema no cambia. |
| **Comando** | `pytest`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto |

---

## 1. Resultado

| Parte | Pasan | Fallan | Errores | Omitidas |
|---|---|---|---|---|
| Todo menos ventas | 1912 | 31 | 2 | 6 |
| Ventas | 739 | 0 | 0 | — |

## 2. Por qué fallan

| Causa | Cuántas | Qué falta |
|---|---|---|
| `No module named 'apps.inventario.servicios'` | 2 archivos (error al cargarlos) | El pedido de la carga de los lotes en inventario (D-734). |
| `NoReverseMatch` con las direcciones `inventario:cargar_lotes`, `agregar_lote`, `aplicar_lotes`, `propuesta_lotes`, `aceptar_propuesta`, `modificar_lotes` y `ver_lotes` | 25 (alta del descuento por expiración, alta manual, fraccionar, CSRF y CP-454) | La ventana de los lotes en inventario, por producto (D-729, D-730). |
| El aviso de fraccionar dice &quot;pantalla de descuentos&quot; | 1 (CP-492) | El aviso nuevo (D-731). |
| `inventario.cargar_lotes` no existe | 3 (CP-1332 y los permisos y roles iniciales) | El permiso renombrado (D-733). |
| CP-1148 y CP-1149 (el botón Pedidos) | 2 | Fallan siempre: el módulo de pedidos no existe. |

Las que pasan son las que no usan la ventana de los lotes ni el permiso. Ventas no usa la ventana.
