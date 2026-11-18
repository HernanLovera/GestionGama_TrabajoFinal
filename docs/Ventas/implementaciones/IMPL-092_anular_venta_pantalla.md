# IMPL-092: anular una venta desde la pantalla

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas (modelo, formularios, vistas, plantillas y estilos de la anulación) |
| **Tipo de cambio** | Paso 9 del plan del módulo, rehecho: decisiones, pruebas ajustadas y nuevas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (04/11/2026): decisiones, pruebas, implementación y los elementos nuevos |
| **Decisiones** | D-383 a D-389 (paso 9 original), D-396 y D-397 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) y D-398 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)) |
| **Pruebas** | CP-761 a CP-771 y CP-776 (pantallas, sección 9); CP-775 (modelo, sección 12) |
| **Documentación** | CU-77; CO-87 y CO-88 con sus DSD; RF-13 |

---

## 1. Qué se resolvió

Ahora se puede anular una venta desde la pantalla de ventas:

- **El botón.** La lista suma la columna "Acciones", con un botón rojo "−" en cada venta. Solo aparece con el permiso `ventas.anular_venta`, que tienen el gerente y el empleado.
- **La ventana de la anulación.** Tiene tres columnas:
  - los datos de la venta y su lista de productos, los mismos de "Ver productos";
  - la razón y las notas.
- **La confirmación.** Pregunta si se quiere anular, avisa que no se puede deshacer y ofrece "Sí, anular" y "Volver".
- **El resultado.** Al anular, la pantalla se recarga con el mensaje de éxito y la operación se anuncia. Si la venta ya está anulada, tiene el plazo vencido o no existe, se informa en la ventana de aviso.

La primera implementación del paso 9 usaba una sola dirección con un campo `accion` y no controlaba los datos con un formulario. El autor la descartó y pidió seguir el patrón del proyecto (como fraccionar un producto) y sus estándares:
- la vista usa solo los datos validados del formulario;
- los permisos se controlan en el servidor;
- no se confía en lo que el usuario no debe elegir.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-396 | Hay cuatro direcciones (`anular_venta`, `confirmar_anulacion`, `volver_anulacion` y `aplicar_anulacion`).<br>• **Control común:** las cuatro controlan el permiso, que la venta exista, que no esté anulada y que el plazo siga vigente.<br>• **El formulario:** `AnularVentaForm` controla la razón y las notas.<br>• **La confirmación:** es una ventana propia y reenvía los datos validados.<br>• **"Volver":** también valida.<br>• **El resguardo:** `Venta.anular` vuelve a controlar todo dentro del bloqueo. |
| D-397 | Las notas se guardan sin los espacios de los extremos. Unas notas de solo espacios quedan nulas. |
| D-398 | `Venta.plazo_anulacion_vigente(fecha=None)` devuelve verdadero o falso. Solo mira el plazo y no cambia nada. `anular` lo usa. |

**En la revisión, el autor:**
- descartó un método aparte que repitiera el control de `anular` (`controlar_anulacion`): el estado de la venta se controla en la vista, como en fraccionar, y el modelo lo vuelve a controlar como resguardo;
- pidió que el método del plazo devuelva solo verdadero o falso, con el nombre `plazo_anulacion_vigente`;
- eligió una ventana de confirmación propia, con el aviso de que no se puede deshacer;
- mantuvo las pruebas del método (405) y del token CSRF (403) en las direcciones de la anulación, y la sesión y el permiso en las cuatro;
- pidió repetir en la vista de la anulación el recorrido de los items, en lugar de compartirlo en una función (`items_de`), como en el resto del módulo;
- aprobó los elementos nuevos: `venta_a_anular`, `ventana_de_anulacion` y las constantes de las plantillas;
- aprobó los casos de los huecos: CP-776, el paso 4 de CP-771 y el control de las columnas de CP-761.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 61 ejecuciones: 37 fallan (las direcciones y el método no existen; la lista no tiene la columna) y 24 pasan (la anulación del modelo, que no cambia). | [Pruebas_FRoja_Ventas_24.md](../pruebas/Pruebas_FRoja_Ventas_24.md) |
| Implementación | Verificada en una copia. Quedaba una parte sin probar: la venta se anula entre el control de la pantalla y la anulación. | — |
| Fase roja del hueco de la implementación | CP-776 falla en el proyecto y con el mutante que no atrapa el rechazo del modelo. Se corrige la prueba de CP-770, que no contaba con el token CSRF oculto. | [Pruebas_FRoja_Ventas_25.md](../pruebas/Pruebas_FRoja_Ventas_25.md) |
| Fase verde | **1905 pasan, 6 omitidas, ninguna falla.** Cobertura de `forms.py`, `views/anulacion.py` y `views/ventas.py`: 100 %. | [Pruebas_FVerde_Ventas_18.md](../pruebas/Pruebas_FVerde_Ventas_18.md) |
| Mutación | **52 de 55 detectados.** V12 ("Volver" con lo enviado) y T04 (el detalle desplegado no ocupa la columna nueva) muestran huecos; A03 es equivalente. | [Pruebas_Mutacion_Ventas_18.md](../pruebas/Pruebas_Mutacion_Ventas_18.md) |
| Fase roja de los huecos de la mutación | CP-771 (paso 4) falla con V12 y CP-761 falla con T04. | [Pruebas_FRoja_Ventas_26.md](../pruebas/Pruebas_FRoja_Ventas_26.md) |
| Fase verde | **1906 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_19.md](../pruebas/Pruebas_FVerde_Ventas_19.md) |
| Mutación | **54 de 55 detectados.** Sobrevive solo A03, que es equivalente. | [Pruebas_Mutacion_Ventas_19.md](../pruebas/Pruebas_Mutacion_Ventas_19.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `plazo_anulacion_vigente(fecha=None)`. `anular` lo usa en lugar del cálculo que tenía adentro. |
| `apps/usuarios/servicios.py` | El permiso `ventas.anular_venta` para gerente y empleado (respuesta provisoria, hasta el módulo de usuarios). |
| `apps/ventas/forms.py` | `AnularVentaForm`: la razón (obligatoria, una de las tres) y las notas (opcionales, hasta 200 caracteres, sin los espacios de los extremos). |
| `apps/ventas/views/anulacion.py` (nuevo) | `venta_a_anular` (el control común), `ventana_de_anulacion` y las cuatro vistas. |
| `apps/ventas/urls.py`, `apps/ventas/views/__init__.py` | Las cuatro direcciones. |
| `_tabla_ventas.html` | La columna "Acciones" con el botón de anular, solo con el permiso. El detalle desplegado ocupa todas las columnas. |
| `ventas.html` | Un clic en cualquier botón de la fila no la despliega. |
| `_detalle_venta.html` (nuevo) | Las dos columnas de "Ver productos", compartidas con la ventana de la anulación. `_modal_productos.html` las incluye. |
| `_modal_anular_venta.html` (nuevo) | La ventana de la anulación. |
| `_modal_confirmar_anulacion.html` (nuevo) | La confirmación. |
| `static/css/ventas.css` | La tercera columna de la ventana. |
| Pruebas | `apps/ventas/tests/test_vistas_anular.py` (reescrito) y CP-775 en `test_registro.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. No hace falta migrar la base. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **1906 pasan, 6 omitidas, ninguna falla.** |
| Verificación manual | A cargo del autor:<br>• la columna "Acciones" y el botón "−" en cada venta;<br>• que un clic en el botón no despliegue la fila;<br>• la ventana de tres columnas;<br>• aceptar sin razón (el navegador lo impide; el servidor también lo controla);<br>• la confirmación con "Sí, anular" y "Volver";<br>• anular una venta y ver el mensaje y la venta "Anulada";<br>• la ventana en una pantalla angosta. |

## 6. Para tener en cuenta

- **La anulación no devuelve el dinero** de una venta cobrada con Mercado Pago: solo cambia la venta (D-388).
- **Corrección pendiente, decidida por el autor** para antes de terminar el módulo de ventas: los lugares del proyecto que leen directamente lo enviado o validan en la vista, en lugar de usar el formulario:
  - en ventas: quitar un producto, la clave de la orden y la simulación del pago;
  - en descuentos: elegir el producto del alta por plazo, quitar un lote y `aplicar_lotes`;
  - las confirmaciones y los "volver" de inventario y descuentos;
  - los filtros de las listas.
- **Siguiente paso del plan:** 9b (la pestaña de reservas), y después los pasos 10 a 12.
