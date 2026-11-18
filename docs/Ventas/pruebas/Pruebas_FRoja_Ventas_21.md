# Pruebas — Fase roja 21 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: corrección del registro, los controles pasan a formularios |
| **Pruebas** | `apps/ventas/tests/test_vistas_registro.py`: CP-691, CP-695, CP-698, CP-699, CP-701, CP-704, CP-709 y CP-712 (ajustados). `apps/ventas/tests/test_vistas_cobro.py`: CP-743 (ajustado) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-390 a D-393, secciones 7 y 8) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_20.md](Pruebas_FRoja_Ventas_20.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

Al revisar el paso 9, el autor marcó que el registro (paso 7, y la confirmación con Mercado Pago del paso 8) controla en la vista, con `if`, lo que se envía, en lugar de usar formularios como el resto del proyecto. Las decisiones D-390 a D-393 lo corrigen:
- los controles van en `AgregarProductoForm`, `ConfirmarVentaForm`, `CobroForm` y `CargasForm`, en `apps/ventas/forms.py`;
- lo cargado es un campo de cada formulario, y `CobroForm` controla el comprobante firmado;
- cada error se informa en su campo: los de agregar, en el código (o en la cantidad, si no es un número); al confirmar, lo cargado (arriba de la lista del comprobante), el método de pago y el comentario; al cobrar, la casilla;
- la plantilla recibe los formularios como `form_agregar_producto`, `form_confirmar_venta` y `form_cobro`.

Hasta ahora las pruebas solo buscaban el texto del error en la ventana. Ahora también verifican que esté en el campo de su formulario (D-363 ya decía &quot;con el error en su dato&quot;), y CP-691 y CP-699 verifican los campos de cada formulario.

## 2. Ejecución

| Corrida | Ejecuciones | Fallan | Pasan | Por qué |
|---|---|---|---|---|
| En el proyecto, `test_vistas_registro.py` y `test_vistas_cobro.py` | 82 | **19** | 63 | Las 19 ejecuciones de los casos ajustados fallan porque la vista no entrega los formularios a la plantilla: `KeyError` de `form_agregar_producto` (7: CP-691, CP-695 ×5, CP-709), `form_confirmar_venta` (10: CP-698 ×5, CP-704, CP-712, CP-743 ×3) y `form_cobro` (2: CP-699, CP-701). Las 63 que pasan son las que no cambiaron. |

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar. Ninguna prueba falla por un error propio.

La parte de CP-698 que verifica que el error de lo cargado aparezca arriba de la lista del comprobante no llega a ejecutarse en esta corrida (la prueba se detiene antes). Se comprobará con la mutación, ubicando el error debajo de la lista.
