# Pruebas — Fase roja 16 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: registrar una venta en efectivo (paso 7) |
| **Pruebas** | `apps/ventas/tests/test_vistas_registro.py`: CP-699 (prueba ajustada) y CP-709 a CP-712 (nuevos) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (sección 7) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_12.md](Pruebas_Mutacion_Ventas_12.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

- **CP-699.** En la mutación 12 sobrevivió T03 (el botón del cobro empieza habilitado): la prueba buscaba la palabra `disabled`, que también contiene el atributo `hx-disabled-elt`. Ahora busca el atributo `disabled`.
- **CP-709 a CP-712.** La fase verde 12 mostró caminos de las vistas del registro que ninguna prueba ejecutaba: el código vacío y la cantidad que no es un número (CP-709); lo cargado roto en cada operación y otras dos formas de lo cargado roto (CP-710); una falla inesperada al registrar (CP-711, con un simulador de la falla); la venta que cambió y ya no se puede armar (CP-712, con un simulador del segundo armado, aprobado por el autor porque es una carrera que no se puede provocar de forma natural).

## 2. Ejecución

La implementación ya está aplicada, así que las pruebas se corrieron en una copia con el código correcto y rompiendo, uno por vez, el camino que cubre cada una.

| Prueba | Código correcto | Con el camino roto |
|---|---|---|
| CP-699: el botón sin el atributo `disabled` (T03) | Pasa | **Falla** |
| CP-709: sin el control del código vacío | Pasa | **Falla** |
| CP-709: sin el aviso de la cantidad que no es un número | Pasa | **Falla** |
| CP-710: se acepta un texto que no es una lista | Pasa | **Falla** (1 de 7) |
| CP-710: se acepta una cantidad que no es finita | Pasa | **Falla** (2 de 7) |
| CP-711: sin el aviso de la falla inesperada | Pasa | **Falla** |
| CP-712: sin el manejo de la venta cambiada que no se puede armar | Pasa | **Falla** |

Cada prueba detecta el camino que cubre y no falla por un error propio.
