# Pruebas — Fase verde 5 (TDD) — General

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | La configuración del servidor (D-760 a D-763) y el tiempo del bloqueo por intentos fallidos (D-765) |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FRoja_General_5.md](Pruebas_FRoja_General_5.md) |
| **Cambio previo a esta ejecución** | Ver [IMPL-145](../implementaciones/IMPL-145_configuracion_del_servidor.md). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas, en el proyecto |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2816** |
| Pasaron (`.`) | **2808** (2069 sin ventas y 739 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes (no hay migración). Hooks de pre-commit (black, ruff y bandit), sin observaciones; black, con la configuración del proyecto, volvió a juntar en una línea cuatro líneas de `apps/usuarios/forms.py` y una de `apps/usuarios/views/sesion.py` que se habían partido al formatear la propuesta fuera del proyecto (solo formato; quedaron como estaban antes).

## 2. Casos

Pasaron CP-1377 a CP-1385 (configuración del servidor) y CP-1151, CP-1152 y CP-1162 (el bloqueo de 20 segundos).

**Interpretación.** Antes pasaban 2799. Suman 9: las pruebas nuevas CP-1377 a CP-1385. CP-1151, CP-1152 y CP-1162 ya existían y siguen pasando, ahora con los 20 segundos.
