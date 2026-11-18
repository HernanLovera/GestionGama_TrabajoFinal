# Pruebas — Fase roja 25 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9), hueco de la implementación |
| **Pruebas** | `apps/ventas/tests/test_vistas_anular.py`: CP-776 (nuevo) y CP-770 (corrección de la prueba) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (sección 9) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_24.md](Pruebas_FRoja_Ventas_24.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

Al verificar la implementación en la copia, quedó una parte sin probar: la venta se anula entre el control de la pantalla (que la ve exitosa y con el plazo vigente) y la anulación, que la bloquea y la rechaza. CP-767 (paso 5) no la alcanza, porque el control de la pantalla ya ve la venta anulada. El autor aprobó el caso CP-776 para cubrirla.

Además, la prueba de CP-770 exigía que los únicos campos ocultos de la confirmación fueran la razón y las notas. Pero el formulario también lleva oculto el token CSRF, como todos los formularios del proyecto (y como lo exige CP-768). La prueba ahora quita el token antes de comparar, y falla si el token no está. El caso no cambia. El autor aprobó la corrección.

## 2. Ejecución

| Corrida | Ejecuciones | Resultado | Por qué |
|---|---|---|---|
| En el proyecto, CP-776 y CP-770 | 4 | **4 fallan** | Las direcciones de la anulación todavía no existen en el proyecto (`NoReverseMatch` de `aplicar_anulacion` y `confirmar_anulacion`). |
| En la copia con la implementación | 4 | 4 pasan | — |
| En la copia, con la implementación sin el manejo del rechazo del modelo al anular | 1 (CP-776) | **Falla** | El rechazo se trata como una falla inesperada: la respuesta pide recargar la página, sin la ventana de aviso. |

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar o de la parte quitada. Ninguna prueba falla por un error propio.
