# IMPL-103: corrección de las pautas en ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas (la lista de ventas y reservas, el registro de una venta y el cobro con Mercado Pago) |
| **Tipo de cambio** | Corrección de las pautas del autor (lo enviado se controla con formularios), más un pedido del autor (la consulta del cobro sin la pantalla de carga): decisiones, pruebas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (08/11/2026): las decisiones, las pruebas, la implementación con sus formularios nuevos, y sacar dos controles que repetían lo que ya hacía el código (P01 y P18) |
| **Decisiones** | D-482 a D-493 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-938 a CP-947 (sección 13), nuevos; CP-705 (paso 3), agregado |
| **Antecedentes** | Relevamiento del 04/11/2026; descuentos (IMPL-096) e inventario (IMPL-097) ya corregidos; el autor dejó ventas para después del módulo de clientes |

---

## 1. Qué se resolvió

Las pantallas de ventas leían varios datos del pedido directamente en la vista. Ahora pasan por formularios, como en el resto del sistema. Lo que ve el usuario no cambia, salvo lo que se corrigió:

- **La lista de ventas:**
  - **Error corregido:** un carácter nulo en el estado, el método de pago o la búsqueda daba un error del servidor. Ahora se ignora.
  - En el cajero o la fecha, el carácter nulo vaciaba la lista; ahora también se ignora.
  - Los enlaces de las páginas (ventas y reservas) llevan solo los filtros validados.
- **El registro de una venta:**
  - quitar un producto, y el método de pago y el comentario al volver a mostrar la carga, pasan por formularios;
  - un método inventado vuelve a "Efectivo";
  - el comentario se toma sin los espacios de los extremos;
  - al volver de un comprobante vencido se conserva el comentario, que antes se perdía.
- **El cobro con Mercado Pago:**
  - la orden del cajero, el resultado de la simulación y los datos del aviso de la pasarela pasan por formularios;
  - **error corregido:** un aviso con la orden como número daba un error del servidor (para la pasarela, una señal de reintentar). Ahora se rechaza como mal formado.
- **La pantalla de carga** ya no aparece cada 3 segundos mientras se espera el pago (pedido del autor).

Quedan como estaban, por decisión del autor: el número de página y el encabezado que indica un pedido de HTMX. En el webhook se siguen leyendo el contenido y la firma, porque la firma se verifica sobre esos datos exactos.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-482 | El alcance de la corrección y lo que queda como está. |
| D-483 | `FiltroVentasForm`: los filtros de la lista. |
| D-484 | Los enlaces de las páginas, solo con lo validado. |
| D-485 | `QuitarProductoForm`. |
| D-486 | El método de pago y el comentario al volver a mostrar la carga. |
| D-487 | Lo cargado cuando "Confirmar venta" tiene un error (opción a). |
| D-488 | El comprobante vencido: lo cargado y el comentario. |
| D-489 | `OrdenCajeroForm`. |
| D-490 | El resultado de la simulación. |
| D-491 | `AvisoPasarelaForm`. |
| D-492 | La consulta del cobro sin la pantalla de carga. |
| D-493 | Cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 16 ejecuciones: 11 fallan (dos de ellas, por errores del servidor reales) y 5 pasan (controles de regresión). | [Pruebas_FRoja_Ventas_33.md](../pruebas/Pruebas_FRoja_Ventas_33.md) |
| Implementación | Verificada en una copia (suite completa, `check`, `makemigrations --check` y hooks) y aplicada con respaldo de los archivos. | — |
| Fase verde | **2249 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_24.md](../pruebas/Pruebas_FVerde_Ventas_24.md) |
| Mutación | **22 de 24.** P01 y P18, equivalentes; además, el comentario del comprobante vencido no tenía prueba. | [Pruebas_Mutacion_Ventas_24.md](../pruebas/Pruebas_Mutacion_Ventas_24.md) |
| Cierre | CP-705 (paso 3), con su fase roja con un mutante; se sacaron las líneas de P01 y P18. | [Pruebas_FRoja_Ventas_34.md](../pruebas/Pruebas_FRoja_Ventas_34.md) |
| Fase verde | **662 pasan** (ventas). | [Pruebas_FVerde_Ventas_25.md](../pruebas/Pruebas_FVerde_Ventas_25.md) |
| Mutación | El mutante del comentario, detectado; sin huecos. | [Pruebas_Mutacion_Ventas_25.md](../pruebas/Pruebas_Mutacion_Ventas_25.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/forms.py` | **Formularios nuevos:** `FiltroVentasForm`, `QuitarProductoForm`, `MetodoYComentarioForm`, `OrdenCajeroForm`, `SimularPagoForm` y `AvisoPasarelaForm`.<br>**Datos guardados aparte:** `CargasForm` guarda lo cargado leído (`cargas_leidas`) y `CobroForm` guarda el comprobante vencido (`comprobante_vencido`). |
| `apps/ventas/views/ventas.py` | Los filtros salen del formulario; los enlaces de las páginas, de lo validado. |
| `apps/ventas/views/registro.py` | Quitar, agregar, volver, cancelar, confirmar y cobrar usan solo lo que validan sus formularios. |
| `apps/ventas/views/cobro.py` | La orden, la simulación y el aviso de la pasarela pasan por sus formularios. |
| `apps/ventas/templates/ventas/partials/_modal_confirmar_venta.html` | `data-sin-carga` en la consulta del estado del cobro. |
| Pruebas | **Nueva:** `apps/ventas/tests/test_vistas_pautas.py`.<br>**Ampliada:** `test_vistas_registro.py` (CP-705, paso 3). |

No hay cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (en una copia). |
| `pytest` | Ver la sección 3. Los formularios y las vistas de ventas, cubiertos al 100 %. |
| Verificación manual | A cargo del autor: en un cobro con Mercado Pago simulado, la rueda de carga ya no aparece cada 3 segundos mientras se espera el pago. |

## 6. Para tener en cuenta

- **Con esto termina la corrección de las pautas** en todo el sistema: descuentos (IMPL-096), inventario (IMPL-097) y ventas (IMPL-103). Clientes se hizo con las pautas desde el principio.
- **Siguiente:** las reservas (pasos 10b a 10d de ventas): la cancelación automática, confirmar con efectivo y confirmar con Mercado Pago.
