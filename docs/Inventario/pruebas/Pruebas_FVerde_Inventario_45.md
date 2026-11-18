# Pruebas — Fase verde 45 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de inventario: las modificaciones del producto bloquean el producto |
| **Pruebas** | Todas las del proyecto; detalle de CP-1020 a CP-1030 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_44.md](Pruebas_FRoja_Inventario_44.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (D-530 a D-535): `modificar` y `modificar_umbral` del empaquetado y `modificar` del fraccionado bloquean el producto, lo releen de la base y rechazan uno dado de baja; `recalcular_precios` bloquea los paquetes en el orden de su clave (`apps/inventario/models.py`); el admin de productos guarda con las operaciones del modelo y un producto dado de baja solo se consulta (`apps/inventario/admin.py`); las pantallas de modificación y de umbral muestran también los errores generales (`apps/inventario/views/productos.py` y `views/umbral.py`). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2357** |
| Pasaron (`.`) | **2351** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

`manage.py check` y `makemigrations --check`: sin problemas ni cambios pendientes. Los hooks de pre-commit (black, ruff, bandit) pasan.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1020 | 1 | PASÓ |
| CP-1021 | 1 | PASÓ |
| CP-1022 | 2 | PASARON |
| CP-1023 | 1 | PASÓ |
| CP-1024 | 2 | PASARON |
| CP-1025 | 2 | PASARON |
| CP-1026 | 2 | PASARON |
| CP-1027 | 2 | PASARON |
| CP-1028 | 2 | PASARON |
| CP-1029 | 2 | PASARON |
| CP-1030 | 1 | PASÓ |

**Interpretación.** Las 18 pruebas nuevas pasan. Antes eran 2333; ninguna prueba anterior se modificó y todas siguen pasando. Las 6 omitidas son las mismas de las ejecuciones anteriores.
