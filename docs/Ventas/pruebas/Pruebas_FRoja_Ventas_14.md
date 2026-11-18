# Pruebas — Fase roja 14 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: pantalla de ventas (paso 6) |
| **Pruebas** | `TestListaVentas::test_paginacion_y_total` (CP-664) y `TestHistorialDeDescuentos::test_muestra_todas_las_entradas` (CP-678) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_10.md](Pruebas_Mutacion_Ventas_10.md) |
| **Cambios en el proyecto** | Las dos pruebas, el paso 3 de CP-664 en su documento y, por pedido del autor, tres referencias a la documentación en comentarios anteriores (`templates/base.html` y `descuentos.html`). |

---

## 1. Motivo

En la verificación por mutación 10 sobrevivieron dos mutaciones por pruebas que no distinguían el error:

- **T07** (el contador de la pantalla completa siempre en plural): CP-664 verificaba el singular solo en la respuesta al filtrar. Se agregó a su paso 3 la pantalla completa.
- **S23** (la cantidad del historial sin formatear): CP-678 buscaba "… tornillo 6 mm 1", que "1,00" también contiene. Se agregó que la cantidad no siga con decimales.

Los resultados esperados no cambian: las pruebas ahora verifican lo que los casos ya decían.

## 2. Ejecución

La implementación ya está aplicada, así que las pruebas se corrieron en una copia con el código correcto y con cada mutación.

| Código | CP-664 | CP-678 |
|---|---|---|
| Correcto | Pasa | Pasa |
| Con T07 | **Falla** | Pasa |
| Con S23 | Pasa | **Falla** |

Cada prueba detecta el hueco que dejó su mutación y no falla por un error propio.
