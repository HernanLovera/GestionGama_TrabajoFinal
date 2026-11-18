# Pruebas — Fase roja 13 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: pantalla de ventas (paso 6) |
| **Pruebas** | `apps/ventas/tests/test_vistas_ventas.py`, `test_vistas_detalle.py` y `test_vistas_historial.py` (CP-657 a CP-681); `apps/comun/tests/test_estilos.py` (CP-684, agregado después de la corrección de los estilos, IMPL-087) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-351 a D-357); CP-684 en [PRUEBAS_general.md](../../general/pruebas/PRUEBAS_general.md) (D-358) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_9.md](Pruebas_Mutacion_Ventas_9.md) |
| **Cambios en el proyecto** | Solo las pruebas, sus datos (`apps/ventas/tests/conftest.py`) y su documentación, aprobadas por el autor. |

---

## 1. Motivo

La pantalla de ventas no existe: la dirección `/ventas/` y el botón del menú están comentados desde que se borró el código anterior (D-330). El autor aprobó la pantalla con sus pestañas, la lista, los filtros, la ventana de los productos y el historial de descuentos (D-351 a D-357).

## 2. Ejecución

`pytest apps/ventas/tests/test_vistas_ventas.py apps/ventas/tests/test_vistas_detalle.py apps/ventas/tests/test_vistas_historial.py`, con el código actual.

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **46** (25 CP) |
| Fallaron | **46** |
| Pasaron | **0** |

Todas fallan con `NoReverseMatch: 'ventas' is not a registered namespace`: las direcciones de la pantalla no existen.

**CP-684** (la pantalla de ventas carga solo sus estilos, en sus dos pestañas) se agregó después, al terminar la corrección de los estilos: sus 2 ejecuciones fallan con el mismo error.

Al verificar la primera propuesta se encontró un error en dos pruebas (CP-677 y CP-681): el pedido "sin sesión" usaba el mismo cliente que ya tenía la sesión iniciada. Se corrigieron para usar un cliente nuevo; no cambia lo que verifican. Ninguna falla por un error de las pruebas; el resto de lo que verifican se comprueba con la implementación propuesta.
