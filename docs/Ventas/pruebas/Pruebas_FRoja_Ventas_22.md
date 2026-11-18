# Pruebas — Fase roja 22 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: corrección del registro con formularios, huecos de la implementación |
| **Pruebas** | `apps/ventas/tests/test_vistas_registro.py`: CP-709 (pasos 3 y 4 nuevos), CP-772 y CP-773 (nuevos) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-391 corregida, D-392, sección 7) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_21.md](Pruebas_FRoja_Ventas_21.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

La implementación con formularios, verificada en una copia, dejó tres partes sin ninguna prueba que las ejecute. El autor aprobó cubrirlas:
- una cantidad &quot;NaN&quot; o &quot;Infinity&quot; al agregar (CP-709, pasos 3 y 4);
- el stock vendido entre el control de &quot;Confirmar venta&quot; y la operación: mostrar la confirmación o crear la orden de Mercado Pago (CP-772);
- un rechazo del registro que no aparece al volver a armar la venta (CP-773).

También se corrigió D-391: `CobroForm` no tiene el campo `cargas`, porque el cobro toma lo cargado del comprobante firmado. Al escribir la prueba de CP-772 se corrigió su resultado esperado: se vuelve a la carga con lo cargado (TOR001 con 2), no con su renglón, porque una venta que ya no se puede armar no muestra renglones (como en CP-704).

## 2. Ejecución

| Corrida | Ejecuciones | Fallan | Pasan | Por qué |
|---|---|---|---|---|
| En el proyecto, sin los formularios | 3 | **3** | 0 | CP-709: `decimal.InvalidOperation`, un error del servidor: el código actual no controla &quot;NaN&quot; antes de armar la venta. CP-772: el código actual no controla con un armado antes de la operación, así que el primer armado (el simulado como correcto) es el de la confirmación, que se muestra sin el error. CP-773: `KeyError` de `form_confirmar_venta`. |
| En la copia, con la implementación propuesta | 44 (todo el archivo) | 0 | **44** | Las tres pruebas nuevas cubren lo que la implementación ya hace. Que detecten cada falla se comprueba con la mutación. |

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar. Ninguna prueba falla por un error propio. La falla de CP-709 en el proyecto confirma que hoy &quot;NaN&quot; produce un error del servidor.
