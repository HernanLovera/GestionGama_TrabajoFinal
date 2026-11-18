# Pruebas — Mutación 30 — Inventario

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Los lotes del producto, paso 2 (D-729 a D-739) |
| **Pruebas** | Las de la ventana de los lotes, el pedido de la carga, fraccionar, el alta del descuento por expiración (con y sin la carga manual), las pantallas de descuentos, CSRF, el modelo de roles y los estilos |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_48.md](Pruebas_FVerde_Inventario_48.md) |
| **Método** | 38 mutantes del código del paso 2, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura |

---

## 1. Resultado

**Primera ejecución: 33 de 38 detectados.** Después de cerrar los huecos (aprobado por el autor, 13/11/2026): **37 de 38**. C01 queda sin prueba: es solo cómo se ve.

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| S01 | El pedido de la carga no mira el permiso | CP-476 |
| S02 | El pedido acepta productos dados de baja | CP-476 |
| S03 | El pedido acepta productos no expirables | CP-476 |
| S04 | El pedido sin unidades por cargar | CP-476 |
| S05 | La propuesta va a la carga | CP-1331 |
| S06 | La carga no anota lo que sigue | CP-1331 |
| S07 | La propuesta no anota lo que sigue | CP-1331 |
| L01 | Modificar sin el permiso de cargar lotes | CP-452 |
| L02 | Ver los lotes solo con el permiso de descuentos | CP-1326 |
| L03 | Ver los lotes solo con el permiso de inventario | CP-1326 |
| L04 | Ver los lotes sin ningún permiso | CP-450 |
| L05 | La ventana de un producto dado de baja | CP-453 |
| L06 | La ventana de un producto no expirable | CP-453 |
| L07 | El precio con un descuento dado de baja | CP-1327 |
| L08 | &quot;Ver lotes&quot; siempre deja modificar | CP-451 |
| L09 | Los lotes en otro orden | CP-455 |
| L10 | Sin el control de la carga pedida sin abrir la ventana | **Sobrevivió**; CP-466, paso 5 (nuevo) |
| L11 | La carga automática pierde lo que sigue | CP-1331 |
| L12 | Aceptar la propuesta no suma el mismo día | CP-485 |
| L13 | Confirmar no borra la lista | **Sobrevivió**; CP-466, paso 4 (nuevo) |
| L14 | El anuncio sin el producto | CP-463 |
| L15 | El mensaje sin el producto | CP-463 |
| L16 | Confirmar no sigue con lo anotado | CP-1331 |
| W01 | El título de &quot;Ver lotes&quot; sin el producto | CP-455 |
| W02 | &quot;P. con descuento&quot; siempre | CP-1327 |
| W03 | El título de la modificación sin el producto | CP-457 |
| N01 | La pantalla no calcula las unidades por cargar | CP-1329 |
| T01 | &quot;Ver lotes&quot; en todos los productos | CP-1328 |
| T02 | El triángulo siempre | CP-1329 |
| T03 | El triángulo sin la cantidad al pasar el mouse | **Sobrevivió**; CP-1329 (la prueba mira el texto que se ve al pasar el mouse) |
| T04 | &quot;Ver lotes&quot; no abre la ventana | CP-1328 |
| C01 | El botón no va a la derecha | **Sobrevivió**; sin prueba (ver abajo) |
| P01 | El aviso de fraccionar dice &quot;pantalla de descuentos&quot; | CP-492 |
| E01 | El alta del descuento no anota lo que sigue | CP-431 |
| E02 | &quot;Ver (N)&quot; abre la ventana con el número del descuento | CP-454 |
| M01 | La migración no cambia la descripción | CP-1032 |
| M02 | La migración no vuelve atrás | **Sobrevivió**; CP-1332, paso 2 (nuevo) |
| M03 | La migración no renombra | CP-451 |

## 2. Los huecos y cómo se cerraron

- **L10:** cuando el sistema pide la carga, la sesión guarda solo lo que sigue, sin la lista. Si llegaba &quot;+&quot; o &quot;Confirmar&quot; antes de abrir la ventana, sin el control la página fallaba. CP-466 suma el paso 5: con la carga pedida y la ventana sin abrir, se pide volver a abrirla.
- **L13:** D-244 dice que la lista se borra al confirmar, pero ningún paso lo probaba. CP-466 suma el paso 4: un segundo &quot;Confirmar&quot; (como desde otra pestaña) pide volver a abrir la ventana, y se anuncia una sola carga.
- **T03:** la prueba buscaba &quot;Faltan cargar 20 unidades&quot; en toda la fila, y lo encontraba en la etiqueta para lectores de pantalla. D-236 dice que el texto aparece al pasar el mouse: la prueba de CP-1329 mira ahora ese texto. El caso no cambia.
- **M02:** CP-1332 probaba solo la ida. Suma el paso 2: deshacer la migración devuelve `descuentos.cargar_lotes` con el mismo id, su descripción anterior y los mismos roles.
- **C01:** sin prueba, por decisión del autor. Es solo la posición del botón (`margin-left: auto`); las pruebas controlan qué hojas de estilo carga cada pantalla, no dónde queda cada elemento. Lo revisa el autor en la pantalla.
