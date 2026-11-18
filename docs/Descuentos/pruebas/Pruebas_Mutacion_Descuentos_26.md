# Pruebas — Mutación 26 — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: lo enviado se controla con formularios (D-413 a D-417) |
| **Código mutado** | `apps/descuentos/forms.py` (los formularios nuevos y los métodos de `DescPorPlazoForm` y `FiltroDescuentosForm`) y las vistas `descuentos.py`, `plazo.py`, `expiracion.py` y `lotes.py` |
| **Pruebas** | Todas las de `apps/descuentos/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_26.md](Pruebas_FVerde_Descuentos_26.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **20** |
| Detectados | **15** |
| Sobreviven | **5** (1 equivalente) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| F01 una pestaña desconocida se usa igual | Detectado | CP-355 |
| F02 un estado desconocido filtra | Detectado | CP-364 |
| F03 la búsqueda conserva los espacios | Detectado | CP-365 |
| F04 sin los valores por defecto | Sobrevive | — |
| F05 los enlaces copian la dirección recibida | Sobrevive | — |
| B01 la búsqueda de productos conserva los espacios | Sobrevive | — |
| A01 la lista repite los productos | Detectado | CP-810 |
| A02 no controla si ya está en la lista | Detectado | CP-378 |
| A03 acepta un producto dado de baja | Detectado | CP-377 |
| P01 las fechas sin dos dígitos | Detectado | CP-380 |
| P02 el alta reenvía lo recibido | Detectado | CP-813 |
| P03 &quot;Cancelar&quot; del alta no valida | Detectado | CP-380 |
| P04 la modificación por plazo reenvía lo recibido | Detectado | CP-814 |
| P05 &quot;Cancelar&quot; de la modificación por plazo no valida | Detectado | CP-811 |
| E01 la modificación por expiración reenvía lo recibido | Detectado | CP-814 |
| E02 &quot;Cancelar&quot; de la modificación por expiración no valida | Detectado | CP-812 |
| L01 quitar acepta cualquier identificador | Sobrevive | — |
| L02 confirmar no controla lo que falta cargar | Detectado | CP-464 |
| L03 aceptar la propuesta guarda aunque falte cargar | Sobrevive | — |
| L04 otro texto de lo que falta cargar | Detectado | CP-464 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| L01 quitar acepta cualquier identificador | Se quita el control de que el lote a quitar esté en la lista. | **Equivalente.** Si el identificador no está en la lista, no hay nada que quitar: la lista queda igual de todos modos. |
| F04 sin los valores por defecto | Si el formulario de filtros no valida, la vista se queda sin pestaña, estado ni búsqueda. | **Hueco.** Ocurre solo si llega un dato que el formulario rechaza, como un carácter nulo (`%00`): con el mutante la pantalla da error; con el sistema, muestra la lista con los valores por defecto. Ninguna prueba envía un filtro así. |
| F05 los enlaces copian la dirección recibida | Los enlaces de las páginas se arman con lo recibido, no con los filtros validados. | **Hueco.** Las pruebas de la paginación usan solo filtros válidos, y con ellos el resultado es el mismo. |
| B01 la búsqueda de productos conserva los espacios | El texto buscado en el alta por plazo no se recorta. | **Hueco.** D-415 dice que la búsqueda se hace sin los espacios de los extremos, pero CP-374 no busca con espacios. |
| L03 aceptar la propuesta guarda aunque falte cargar | En lugar de volver a la ventana para completar la carga, intenta guardar. | **Hueco.** El guardado lo rechaza y la ventana se muestra igual con la propuesta, pero con el error &quot;Faltan cargar 20 unidades.&quot;. CP-486 no dice que no debe aparecer ese error. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/pautas_desc/mut_a.log`, `mut_b.log` y `mut_c.log`).

## 3. Cierre de los huecos

Aprobado por el autor (07/11/2026):

- **CP-374:** un paso nuevo busca &quot;  tornillos  &quot; (con espacios en los extremos) y sugiere TOR001 y TOR002.
- **CP-486:** lo esperado del paso 1 agrega que la ventana no muestra ningún error.
- **CP-816 (nuevo), filtros con datos alterados:** con un carácter nulo en la búsqueda, en el estado o en la pestaña, la lista se muestra con los valores por defecto, sin error; con un estado desconocido y más de una página, el enlace a la página 2 no lleva ese estado.
