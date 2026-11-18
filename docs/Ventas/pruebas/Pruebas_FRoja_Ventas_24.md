# Pruebas — Fase roja 24 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9), rehecho con un formulario y una dirección por paso |
| **Pruebas** | `apps/ventas/tests/test_vistas_anular.py`: CP-761 a CP-771 (ajustados a D-396 y D-397). `apps/ventas/tests/test_registro.py`: CP-775 (nuevo, en `TestAnularLaVenta`) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-396, D-397, sección 9) y [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-398, sección 12) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_23.md](Pruebas_FRoja_Ventas_23.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

La primera implementación del paso 9 usaba una sola dirección con un campo `accion` y no controlaba la razón y las notas con un formulario. El autor la descartó y pidió seguir el patrón del proyecto (como fraccionar un producto) y sus estándares: la vista usa solo los datos validados del formulario, controla los permisos en el servidor y no confía en lo que el usuario no debe elegir. Las decisiones lo definen así:
- **D-396:** cuatro direcciones (`anular_venta`, `confirmar_anulacion`, `volver_anulacion` y `aplicar_anulacion`), que controlan primero el permiso, que la venta exista, que no esté anulada y que el plazo siga vigente. La razón y las notas se controlan en `AnularVentaForm`. La confirmación es una ventana propia, con los datos validados ocultos. "Volver" también valida.
- **D-397:** las notas se guardan sin los espacios de los extremos.
- **D-398:** `Venta.plazo_anulacion_vigente(fecha=None)` informa si el plazo sigue vigente.

Los casos cambian así:
- **CP-767:** la venta que ya no se puede anular se prueba en las tres direcciones que reciben datos.
- **CP-768:** prueba la sesión y el permiso en las cuatro direcciones, el método en las cuatro y el token CSRF en las tres que reciben datos.
- **CP-766 y CP-771:** verifican que el error aparezca debajo de su dato, y CP-771 suma "Volver" con datos alterados.
- **CP-765 y CP-770:** suman las notas con espacios.

## 2. Ejecución

| Corrida | Ejecuciones | Fallan | Pasan | Por qué |
|---|---|---|---|---|
| En el proyecto, `test_vistas_anular.py` y `TestAnularLaVenta` de `test_registro.py` | 61 | **37** | 24 | Las 34 ejecuciones de la pantalla fallan porque las cuatro direcciones no existen (`NoReverseMatch`: `confirmar_anulacion` 14, `anular_venta` 9, `aplicar_anulacion` 6, `volver_anulacion` 4) o porque la lista no tiene la columna "Acciones" (CP-761). Las 3 de CP-775 fallan porque la venta no tiene el método `plazo_anulacion_vigente` (`AttributeError`). Las 24 que pasan son las pruebas de la anulación en el modelo ya aprobadas (CP-645 a CP-654), que no cambian. |

**Ejecuciones de cada caso de la pantalla:** CP-761 1, CP-762 1, CP-763 4, CP-764 1, CP-765 1, CP-766 4, CP-767 11, CP-768 4, CP-769 1, CP-770 3 y CP-771 3.

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar. Ninguna prueba falla por un error propio.
