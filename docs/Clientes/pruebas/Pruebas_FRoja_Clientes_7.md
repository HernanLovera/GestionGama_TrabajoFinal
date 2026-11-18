# Pruebas — Fase roja 7 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la notificación de las promociones (paso 4 del plan) |
| **Pruebas** | `apps/clientes/tests/test_notificacion_promociones.py` (CP-896 a CP-907) y, en `apps/clientes/tests/test_vistas_abm.py`, las pruebas de CP-870 y CP-885 con los textos nuevos de los correos de registro y de baja |
| **Documentos de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (D-454, D-456 a D-464) y [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (CP-870, CP-885) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_6.md](Pruebas_Mutacion_Clientes_6.md) |
| **Corrida conjunta** | [Pruebas_FRoja_Descuentos_29.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_29.md) (cuándo descuentos pide la notificación) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (07/11/2026). |

---

## 1. Ejecución

En el proyecto:

| Pruebas | Fallan | Pasan |
|---|---|---|
| `test_notificacion_promociones.py` | 14 (el archivo no se puede cargar) | 0 |
| `test_vistas_abm.py` | 2 | 36 |

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| La notificación de las promociones (CP-896 a CP-907) | 14 | El archivo no se puede cargar: todavía no existen `EnlaceReserva`, el punto de contacto `notificar_promocion` ni la tarea `enviar_promocion`. |
| Los correos de registro y de baja (CP-870 y CP-885) | 2 | Los correos tienen los textos anteriores (D-446), no los de D-458. |

Todas fallan por lo que falta implementar.

La tarea del envío se llama `enviar_promocion` y recibe el id del descuento y la fecha: es el nombre que usan las pruebas para simularla (CP-896) y para correrla directamente (D-464). Black (el del hook del proyecto) reacomodó algunas líneas de las pruebas nuevas.
