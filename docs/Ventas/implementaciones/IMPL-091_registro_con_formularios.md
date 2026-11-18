# IMPL-091: los controles del registro pasan a formularios

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas (formularios, vistas y plantillas del registro) |
| **Tipo de cambio** | Corrección de los pasos 7 y 8 del plan del módulo, pedida por el autor durante el paso 9: decisiones, pruebas ajustadas y nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (01/11/2026): decisiones, pruebas, implementación y los elementos nuevos |
| **Decisiones** | D-390 a D-395 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-691, CP-693, CP-695, CP-698, CP-699, CP-701, CP-702, CP-704, CP-709, CP-712 y CP-743 ajustados; CP-772, CP-773 y CP-774 nuevos |
| **Documentación** | CU-76 (pasos 3 a 10, excepciones 8a a 8c); RF-14 |

---

## 1. Qué se resolvió

Al revisar el paso 9, el autor marcó que el registro de una venta controlaba en la vista, con `if`, lo que enviaba la ventana, en lugar de usar formularios como el resto del proyecto. Ahora:

- **Cada botón de la ventana tiene su formulario**, en `apps/ventas/forms.py`:
  - "Agregar" usa `AgregarProductoForm`;
  - "Confirmar venta" usa `ConfirmarVentaForm`, con efectivo y con Mercado Pago;
  - "Confirmar el cobro" usa `CobroForm`;
  - quitar, volver y cancelar usan `CargasForm`.

  Las vistas ya no controlan nada: solo usan los formularios.
- **Cada error aparece debajo de su campo:**
  - los de agregar, en el código; la cantidad que no es un número, en la cantidad;
  - al confirmar, los de lo cargado arriba de la lista del comprobante, y el método de pago y el comentario en su campo;
  - al cobrar, el de la casilla.
- **Los mensajes no cambiaron.**
- **Se corrigió un error que existía:** una cantidad "NaN" o "Infinity" producía un error del servidor. Ahora responde "La cantidad debe ser un número.".
- **Dos detalles que no estaban documentados quedaron decididos:**
  - la cantidad acepta la coma y el punto decimal;
  - el comentario se guarda sin los espacios de los extremos.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-390 | Los controles del registro van en cuatro formularios de `apps/ventas/forms.py`, no en la vista. Dos formularios separados en la ventana de la carga, uno por botón, como la ventana de los lotes. Los mismos mensajes. |
| D-391 | `cargas` es un campo de `CargasForm`, `AgregarProductoForm` y `ConfirmarVentaForm`. `CobroForm` controla el comprobante firmado y no tiene `cargas`: el cobro toma lo cargado del comprobante. |
| D-392 | Dónde va cada error. Los errores de `Venta.armar` al agregar van en el código. Lo que informa `Venta.registrar` al registrar lo agrega la vista al formulario. |
| D-393 | La plantilla recibe `form_agregar_producto`, `form_confirmar_venta` y `form_cobro`; los campos conservan sus nombres. |
| D-394 | La cantidad acepta la coma y el punto decimal. |
| D-395 | El comentario se guarda sin los espacios de los extremos. |

**En la revisión, el autor:**
- pidió trabajar como en el resto del proyecto y usar formularios en lugar de controles con `if` en la vista;
- eligió dos formularios separados para "Agregar" y "Confirmar venta";
- pidió que las etiquetas de la plantilla correspondan a los nombres de las clases;
- pidió que nada se implemente directamente en el proyecto: la implementación se verificó en una copia y se aplicó solo con su aprobación;
- aprobó cubrir los huecos de la implementación (CP-772, CP-773 y los pasos de "NaN") y los de la mutación 16 (D-394, D-395 y CP-774);
- aprobó los elementos nuevos: `forms.py` con sus cuatro formularios. También aprobó mover a ese archivo `leer_cargas`, `ROTO` y `FIRMA`, y los parámetros nuevos de `ventana_de_carga` y `ventana_de_confirmacion`.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 82 ejecuciones del registro y del cobro: 19 fallan, porque la vista no entrega los formularios a la plantilla. | [Pruebas_FRoja_Ventas_21.md](../pruebas/Pruebas_FRoja_Ventas_21.md) |
| Implementación | Verificada en una copia (todas pasan, salvo las 25 de la anulación en pausa). Quedaban tres partes sin probar. | — |
| Fase roja de los huecos de la implementación | CP-709 (pasos 3 y 4), CP-772 y CP-773 fallan en el proyecto. CP-709 falla con un error del servidor, que confirma la falla con "NaN". | [Pruebas_FRoja_Ventas_22.md](../pruebas/Pruebas_FRoja_Ventas_22.md) |
| Fase verde | **1866 pasan, 6 omitidas.** Fallan solo las 25 de la anulación (paso 9, en pausa). Cobertura de `forms.py` y `views/registro.py`: 100 %. | [Pruebas_FVerde_Ventas_16.md](../pruebas/Pruebas_FVerde_Ventas_16.md) |
| Mutación | **33 de 36 detectadas.** F02 (la coma), F13 (los espacios) y R03 (volver o quitar sin poder armar) muestran huecos. | [Pruebas_Mutacion_Ventas_16.md](../pruebas/Pruebas_Mutacion_Ventas_16.md) |
| Fase roja de los huecos de la mutación | CP-702 falla en el proyecto. CP-693 falla con el mutante F02, y CP-774 con el mutante R03. | [Pruebas_FRoja_Ventas_23.md](../pruebas/Pruebas_FRoja_Ventas_23.md) |
| Fase verde | **1867 pasan, 6 omitidas.** Fallan solo las 25 de la anulación. | [Pruebas_FVerde_Ventas_17.md](../pruebas/Pruebas_FVerde_Ventas_17.md) |
| Mutación | **36 de 36 detectadas.** | [Pruebas_Mutacion_Ventas_17.md](../pruebas/Pruebas_Mutacion_Ventas_17.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/forms.py` (nuevo) | `CargasForm`, `AgregarProductoForm`, `ConfirmarVentaForm` y `CobroForm`. Contiene también `leer_cargas`, `ROTO` y `FIRMA`, movidos desde la vista sin cambios. Lo cargado roto lleva el código `rotas` y el comprobante vencido el código `vencida`: la vista los responde con el aviso, no en el campo. |
| `apps/ventas/views/registro.py` | Las vistas usan los formularios. `ventana_de_carga` recibe los dos formularios y los errores del registro, y si lo cargado ya no se puede armar, controla el formulario de confirmar la venta para mostrar el error en lo cargado. `ventana_de_confirmacion` recibe el formulario del cobro. |
| `apps/ventas/templates/ventas/partials/_modal_registrar_venta.html` | Cada error debajo de su campo; los de lo cargado, arriba de la lista. El método y el comentario salen del formulario. Sigue siendo un solo `<form>` HTML, para que al agregar un producto el método y el comentario vuelvan como estaban. |
| `apps/ventas/templates/ventas/partials/_modal_confirmar_venta.html` | El error de la casilla, debajo de la casilla. |
| Pruebas | `apps/ventas/tests/test_vistas_registro.py` y `test_vistas_cobro.py`: la ayuda `en_el_campo` y los casos ajustados y nuevos. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. No hace falta migrar la base. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en la copia). |
| `pytest` | **1867 pasan, 6 omitidas.** Fallan las 25 de la anulación, en pausa. |
| Verificación manual | A cargo del autor:<br>• cargar un producto inexistente y ver el error debajo del código;<br>• escribir "abc" en la cantidad;<br>• confirmar sin productos y ver el error arriba de la lista;<br>• confirmar el cobro sin la casilla (habilitando el botón con las herramientas del navegador);<br>• cargar "2,5" en un fraccionado. |

## 6. Para tener en cuenta

- **Error que existía, corregido.** Una cantidad "NaN" o "Infinity" rompía la ventana con un error del servidor.
- **Una venta que ya no se puede armar no muestra renglones,** igual que antes: la ventana conserva lo cargado y muestra el error en lo cargado.
- **Durante el trabajo** ejecuté por error `git init` en la carpeta del proyecto. Como ya era un repositorio, solo se reinicializó, sin cambios en el historial, las ramas ni los archivos.
- **Pendiente:** el paso 9 (anular una venta desde la pantalla) sigue en pausa, con sus pruebas escritas (CP-761 a CP-771). Su implementación, que estaba hecha en una copia, se rehará con formularios y con las cuatro direcciones del patrón del proyecto (mostrar, confirmar, volver, aplicar), como se habló con el autor.
- **Corrección posible, a decidir:** en descuentos, `aplicar_lotes` controla en la vista que no falten unidades por cargar (`if por_cargar > 0`). El autor puede decidir si se pasa a un formulario.
