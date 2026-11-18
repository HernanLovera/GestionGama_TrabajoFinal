# Pruebas — Fase roja 35 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: la cancelación automática de las reservas y el correo de la cancelación (paso 10b) |
| **Pruebas** | `apps/ventas/tests/test_cancelacion_automatica.py` (CP-948 a CP-960) |
| **Documentos de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-494 a D-501, secciones 20 y 21) y [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (CP-958 y CP-959, sección 14) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_25.md](Pruebas_Mutacion_Ventas_25.md) |
| **Corrida conjunta** | [Pruebas_FRoja_Descuentos_30.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_30.md) (CP-961 y CP-962) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (08/11/2026). |

---

## 1. Ejecución

En el proyecto, las 17 pruebas del archivo fallan: **el archivo no se puede cargar** porque todavía no existe `cancelar_reservas_obsoletas` en `apps/ventas/servicios.py` (D-496).

Todas fallan por lo que falta implementar.

Al escribir las pruebas se ajustaron los documentos (antes de esta ejecución):
- **Las reservas de los datos:** se guardan directamente en la base, con los importes del alta. Desde un enlace no se podría armar RVA-00000003 (solo del lote del 15/11), porque el alta toma primero el lote que vence antes.
- **CP-961, paso 4:** primero se desactiva el plazo y después se da de baja (un plazo dado de baja no se desactiva).

Black reacomodó algunas líneas de las pruebas nuevas.
