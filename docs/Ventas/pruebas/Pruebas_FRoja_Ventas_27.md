# Pruebas — Fase roja 27 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: la pestaña de reservas (paso 9b) |
| **Pruebas** | `apps/ventas/tests/test_vistas_reservas.py` (nuevo: CP-661, CP-778 a CP-791); `apps/ventas/tests/test_models.py` (CP-575 y CP-576 ajustados, CP-777 nuevo); los datos de las reservas en `conftest.py`, `test_servicios.py` (CP-655, CP-656) y en CP-108 de inventario |
| **Documentos de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (secciones 10 y 11), [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (sección 4) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_26.md](Pruebas_FRoja_Ventas_26.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. CP-661 pasó de `test_vistas_ventas.py` a `test_vistas_reservas.py`. |

---

## 1. Ejecución

En el proyecto, con `test_vistas_reservas.py`, `test_models.py` y `test_servicios.py` de ventas y `test_models.py` de inventario:

| Resultado | Ejecuciones |
|---|---|
| Fallan | 36 |
| Con error en la preparación | 174 |
| Pasan | 421 |
| Omitidas | 4 |

## 2. Por qué fallan

- **Todas las fallas y los errores tienen el mismo motivo:** `Reserva` todavía no tiene `subtotal` ni `descuento_total` (D-399), así que crear una reserva con esos datos da `TypeError`.
- **Los 174 errores son de la preparación:** las fixtures que crean reservas (`reserva`, `reservas_de_pantalla`) fallan antes de llegar a la prueba. Eso alcanza a las pruebas de las pantallas nuevas y a las del modelo que usan una reserva.
- **Las 36 fallas** son las pruebas que arman la reserva dentro de la prueba: las de la reserva en el modelo (CP-576, CP-582, CP-588, CP-777), el punto de contacto (CP-655, CP-656) y CP-108 de inventario.

Como este motivo tapa a los demás, se corrió una segunda fase roja en una copia con un esqueleto ([Pruebas_FRoja_Ventas_28.md](Pruebas_FRoja_Ventas_28.md)).
