# Pruebas — Fase roja 39 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de ventas: el admin (paso 11) |
| **Pruebas** | `apps/ventas/tests/test_admin.py` (CP-1012 a CP-1014) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-526, D-527, D-529, sección 24) |
| **Corrida conjunta** | [Pruebas_FRoja_Clientes_13.md](../../Clientes/pruebas/Pruebas_FRoja_Clientes_13.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_31.md](Pruebas_Mutacion_Ventas_31.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (09/11/2026). |

---

## 1. Ejecución

En el proyecto: **3 pruebas, las 3 fallan.**

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| CP-1012 a CP-1014 | 3 | Las ventas, las reservas, el historial de descuentos y las órdenes de pago todavía no están en el admin: no existen sus páginas. |

Todas fallan por lo que falta implementar.

Al implementar, en la copia, dos pruebas fallaron por errores de las pruebas, no del admin, y se corrigieron sin cambiar lo que verifican:

- **CP-1014:** la búsqueda de campos editables en los items tomaba también el campo oculto con el id de cada item, que Django siempre incluye y no se puede completar.
- **CP-1016 (clientes):** ver el registro de clientes.
