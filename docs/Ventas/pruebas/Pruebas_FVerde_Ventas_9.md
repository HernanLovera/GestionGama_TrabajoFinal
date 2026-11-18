# Pruebas — Fase verde 9 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: punto de contacto con inventario (paso 5) |
| **Pruebas** | Todas las del proyecto; detalle de CP-655, CP-656 y CP-108 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_12.md](Pruebas_FRoja_Ventas_12.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-086, D-349): `producto_en_reserva_pendiente` en `apps/ventas/servicios.py`, y la descripción del archivo y de la función sin referencias a la documentación. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1679** |
| Pasaron (`.`) | **1673** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura de `apps/ventas/servicios.py`: 100 %.

## 2. Casos

| CP | Prueba | Resultado |
|---|---|---|
| CP-655 | `TestProductoEnReservaPendiente::test_solo_una_reserva_pendiente_cuenta` | PASÓ |
| CP-656 | `TestProductoEnReservaPendiente::test_el_paquete_y_su_fraccionado_por_separado[fraccionado]` | PASÓ |
| CP-656 | `TestProductoEnReservaPendiente::test_el_paquete_y_su_fraccionado_por_separado[paquete]` | PASÓ |
| CP-108 | `TestIntegracionConOtrosModulos::test_baja_con_reserva_pendiente` (inventario) | PASÓ |

**Interpretación.** Los 4 casos pasan, y los 4 fallaban en la fase roja. Las omitidas bajan de 7 a 6: CP-108 ya se ejecuta. Las 6 que quedan esperan a pedidos y proveedores. El resto del proyecto sigue pasando.
