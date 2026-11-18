# Pruebas — Fase roja 13 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de clientes: el admin (paso 11 del plan de ventas) |
| **Pruebas** | `apps/clientes/tests/test_admin.py` (CP-1015 a CP-1017) |
| **Documentos de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (D-528, sección 11); D-529 en [PRUEBAS_ventas_modelos.md](../../Ventas/pruebas/PRUEBAS_ventas_modelos.md) |
| **Corrida conjunta** | [Pruebas_FRoja_Ventas_39.md](../../Ventas/pruebas/Pruebas_FRoja_Ventas_39.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_10.md](Pruebas_Mutacion_Clientes_10.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (09/11/2026). |

---

## 1. Ejecución

En el proyecto: **3 pruebas, las 3 fallan.**

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| CP-1015 a CP-1017 | 3 | Los clientes y los enlaces de reserva todavía no están en el admin: no existen sus páginas ni su configuración. |

Todas fallan por lo que falta implementar.

Al implementar, en la copia, la prueba de CP-1016 falló por un error de la prueba, no del admin, y se corrigió sin cambiar lo que verifica: pedía el formulario del admin sin indicar que era una modificación, y Django armaba el del alta. Ahora lo pide como modificación (`change=True`).
