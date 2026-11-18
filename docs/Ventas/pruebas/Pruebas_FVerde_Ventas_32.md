# Pruebas — Fase verde 32 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de ventas: el admin (paso 11), con el admin de clientes |
| **Pruebas** | Todas las del proyecto; detalle de CP-1012 a CP-1017 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_39.md](Pruebas_FRoja_Ventas_39.md) |
| **Corrida conjunta** | [Pruebas_FVerde_Clientes_11.md](../../Clientes/pruebas/Pruebas_FVerde_Clientes_11.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (09/11/2026, opción a: sin una clase común de solo lectura), verificada antes en una copia (suite completa, `check`, `makemigrations --check` y hooks de pre-commit) y aplicada con respaldo del archivo reemplazado: `apps/ventas/admin.py` (ventas e items, reservas e items, historial de descuentos y órdenes de pago, de solo lectura) y `apps/clientes/admin.py` (nuevo: clientes, con la modificación por `Cliente.modificar` y la acción de la baja, y enlaces de reserva de solo lectura). Sin cambios en la base. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2337** |
| Pasaron (`.`) | **2331** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Hooks de pre-commit, `check` y `makemigrations --check`: sin problemas. Cobertura de `apps/ventas/admin.py` y `apps/clientes/admin.py`: 100 %.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1012 a CP-1014 (ventas) | 3 | PASARON |
| CP-1015 a CP-1017 (clientes) | 3 | PASARON |

## 3. Ajustes de las pruebas

Al implementar, en la copia, las pruebas de CP-1014 y CP-1016 fallaron por errores de las pruebas, no del admin, y se corrigieron sin cambiar lo que verifican (ver las fases rojas 39 de ventas y 13 de clientes).
