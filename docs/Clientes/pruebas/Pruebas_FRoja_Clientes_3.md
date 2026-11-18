# Pruebas — Fase roja 3 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la lista con la búsqueda (paso 2 del plan) |
| **Pruebas** | `apps/clientes/tests/test_vistas_clientes.py` (CP-850 a CP-862) |
| **Documento de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (D-434 a D-440) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_2.md](Pruebas_Mutacion_Clientes_2.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (07/11/2026). |

---

## 1. Ejecución

En el proyecto:

| Resultado | Ejecuciones |
|---|---|
| Fallan | 28 |
| Pasan | 0 |

## 2. Por qué fallan

Las 28 fallan porque la pantalla de clientes todavía no existe: la dirección `clientes:clientes` no está registrada (`NoReverseMatch`). También CP-852 con el cajero, que espera que el menú no tenga el botón Clientes: hoy el botón aparece para todos, sin ningún enlace.

Todas fallan por lo que falta implementar. Black (el del hook del proyecto) solo juntó en una línea dos verificaciones de CP-854.
