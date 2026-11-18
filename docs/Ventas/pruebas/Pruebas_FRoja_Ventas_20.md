# Pruebas — Fase roja 20 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9), con la confirmación |
| **Pruebas** | `apps/ventas/tests/test_vistas_anular.py`: CP-761 a CP-769 (CP-764 a CP-767 y CP-769 ajustados) y CP-770 a CP-771 (nuevos) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-389, sección 9) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_19.md](Pruebas_FRoja_Ventas_19.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

Al revisar la primera implementación, el autor pidió una ventana de confirmación antes de anular (D-389), que cambia D-387:
- &quot;Aceptar&quot; ya no anula: controla la venta, la razón y las notas, y abre la confirmación;
- la confirmación muestra ¿Está seguro de que quiere anular la venta VTA-…? Esta acción no se puede deshacer., con &quot;Sí, anular&quot; y &quot;Volver&quot;;
- &quot;Volver&quot; regresa a la ventana de la anulación con todo como se había cargado.

CP-764, CP-765 y CP-769 ahora anulan con &quot;Sí, anular&quot;. CP-766 y CP-767 suman un paso cada uno: confirmar con datos alterados, y confirmar después de que otro usuario anuló la venta. CP-770 y CP-771 son nuevos.

## 2. Ejecución

| Corrida | Ejecuciones | Fallan | Pasan | Por qué |
|---|---|---|---|---|
| En el proyecto, sin nada del paso 9 | 25 | **25** | 0 | 24, porque la dirección `anular_venta` no existe; CP-761, porque falta la columna &quot;Acciones&quot;. |
| En una copia, con la primera implementación (&quot;Aceptar&quot; anulaba) | 25 | **6** | 19 | Fallan las que piden la confirmación: CP-764 (aceptar ya anulaba), el paso 5 de CP-767 y CP-770 y CP-771 (no hay confirmación ni &quot;Volver&quot;). Las 19 que pasan no dependen de la confirmación: el botón, la ventana, los avisos, los errores de datos, el acceso y la anulación enviada con &quot;Sí, anular&quot;. |

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar. Ninguna prueba falla por un error propio.
