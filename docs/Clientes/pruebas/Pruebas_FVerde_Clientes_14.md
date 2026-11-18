# Pruebas — Fase verde 14 (TDD) — Clientes (y usuarios y roles)

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | La reactivación de clientes (CU-127) y de usuarios (CU-128), y el permiso de reactivar clientes |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_16.md](Pruebas_FRoja_Clientes_16.md) |
| **Cambio previo a esta ejecución** | D-744 a D-752: ver [IMPL-142](../implementaciones/IMPL-142_reactivar_clientes_y_usuarios.md). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas, en el proyecto, después de migrar la base real |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2788** |
| Pasaron (`.`) | **2780** (2041 sin ventas y 739 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes. Hooks de pre-commit (black, ruff y bandit), sin observaciones.

## 2. Casos

Pasaron todos los casos nuevos y cambiados:

| Documento | Casos |
|---|---|
| Modelo de clientes | CP-1337 a CP-1340 |
| Pantallas de clientes | CP-1341 a CP-1347 |
| Modelo de usuarios | CP-1348 a CP-1351 y CP-1126 |
| Pantallas de usuarios | CP-1352 a CP-1360 |
| Modelo de roles | CP-1361, y CP-1032, CP-1033, CP-1121 y CP-1122 con 32 permisos |
| Pantallas de roles | CP-1193 y CP-1227 (cuentan los permisos de la base: pasan sin cambiar la prueba) |

**Interpretación.** Antes pasaban 2755. Suman las 25 pruebas nuevas (4 del modelo y el admin de clientes, 7 de su pantalla, 4 del modelo de usuarios, 9 de su pantalla y 1 de la migración).
