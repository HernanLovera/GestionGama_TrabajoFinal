# Pruebas — Fase verde 20 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Vincular la cuenta de Google (CU-129) |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_14.md](Pruebas_FRoja_Usuarios_14.md) |
| **Cambio previo a esta ejecución** | D-753 a D-756: ver [IMPL-143](../implementaciones/IMPL-143_vincular_la_cuenta_de_google.md). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas, en el proyecto |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2806** |
| Pasaron (`.`) | **2798** (2059 sin ventas y 739 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes (este paso no tiene migración). Hooks de pre-commit (black, ruff y bandit), sin observaciones. Después de cerrar el hueco de la mutación (un paso más en CP-1368), la suite se volvió a correr con el mismo resultado.

## 2. Casos

Pasaron todos los casos nuevos y cambiados:

| Documento | Casos |
|---|---|
| Modelo de usuarios | CP-1362 a CP-1364 |
| Pantallas de usuarios | CP-1265 y CP-1365 a CP-1375 |

**Interpretación.** Antes pasaban 2780. Suman las 18 pruebas nuevas: 4 del modelo (CP-1362 con dos variantes) y 14 de la pantalla (CP-1372 con cuatro variantes).
