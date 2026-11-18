# Pruebas — Fase verde 12 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de clientes: solo vale el último enlace de cada promoción (corrección D-582) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1136 a CP-1140 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_14.md](Pruebas_FRoja_Clientes_14.md) |
| **Cambio previo a esta ejecución** | La corrección aprobada por el autor (10/11/2026) en `apps/clientes/models.py`: `EnlaceReserva.abrir` rechaza un enlace si existe otro del mismo cliente y del mismo descuento registrado después, con el mensaje El enlace ya no es válido: te enviamos uno más nuevo para esta promoción., después del control de un enlace usado y antes del vencimiento. Sin cambios en la base de datos. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2488** |
| Pasaron (`.`) | **2482** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la corrección se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1136 a CP-1139 | 4 | PASARON |
| CP-1140 | 1 | PASÓ |

**Interpretación.** Pasan los 5 casos que fallaban en la fase roja, y el resto del proyecto sigue pasando: antes eran 2477; se suman los 5 nuevos. Las 6 omitidas son las de siempre.
