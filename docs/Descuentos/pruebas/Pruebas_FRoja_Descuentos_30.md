# Pruebas — Fase roja 30 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de descuentos: los descuentos aplicados en reservas pendientes (paso 10b de ventas) |
| **Pruebas** | `apps/descuentos/tests/test_reservas_pendientes.py` (CP-961 y CP-962) |
| **Documentos de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-502, sección 29) y [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (D-503, sección 22) |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_29.md](Pruebas_FRoja_Descuentos_29.md) |
| **Corrida conjunta** | [Pruebas_FRoja_Ventas_35.md](../../Ventas/pruebas/Pruebas_FRoja_Ventas_35.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (08/11/2026). |

---

## 1. Ejecución

En el proyecto: **5 pruebas, 4 fallan y 1 pasa.**

| Prueba | Por qué falla |
|---|---|
| CP-961, pasos 1 a 3 | La baja de Verano se hace (no se lanza el rechazo). |
| CP-962, paso 1 | El botón de la baja abre la confirmación, sin el aviso del rechazo. |
| CP-962, paso 2 | Al confirmar, la baja se hace. |
| CP-962, paso 3 | La desactivación se hace. |

**La que pasa:** CP-961, paso 4 (sin reservas pendientes se puede desactivar y dar de baja). Es un control de regresión: hoy ya funciona así y la regla nueva no debe cambiarlo.
