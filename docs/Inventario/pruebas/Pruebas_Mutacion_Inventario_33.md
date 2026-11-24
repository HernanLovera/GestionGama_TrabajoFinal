# Pruebas — Mutación 33 — Inventario

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Alcance** | La modificación del precio de compra en masa (D-1283 a D-1294): el formulario, el modelo, el log, las vistas, el botón de la pantalla y la notificación |
| **Pruebas** | CP-2248 a CP-2261 (`apps/inventario/tests/test_vistas_precio_en_masa.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_51.md](Pruebas_FVerde_Inventario_51.md) |
| **Método** | Mutantes en una copia del proyecto. Cada uno se aplica, se corren esas pruebas y se restaura. Dos vueltas: la primera con 40 mutantes; la segunda, después de los cambios que decidió el autor, con 39. |

---

## 1. Resultado

**Primera vuelta: 32 de 40 detectados.** Sobrevivieron F13, F17, M01, M03, M05, A01, V04 y V09. El autor decidió qué hacer con cada uno (respuestas 1213 a 1221, 24/11/2026; ver la sección 2).

**Segunda vuelta: 35 de 39 detectados.** F13 ya no existe porque se quitó el control. Los cuatro que sobreviven son los que el autor decidió dejar así.

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| F01 | La ventana abre con &quot;Disminuir&quot; | CP-2248 |
| F02 | El porcentaje acepta 0 | CP-2252 |
| F03 | Al disminuir se acepta 100 | CP-2252 |
| F04 | El tope de 99 también al aumentar | CP-2255 |
| F05 | Sin el aviso de que ningún producto cumple los filtros | CP-2251 |
| F06 | Todos los filtros en &quot;---&quot; alcanzan todo | CP-2251 |
| F07 | Alcanza los productos dados de baja | CP-2250, 2252, 2253, 2256, 2260, 2261 |
| F08 | Alcanza los de precio de compra 0 | CP-2250, 2252, 2253, 2256, 2260, 2261 |
| F09 | &quot;Todas&quot; en marca, modelo o tamaño filtra | CP-2250 |
| F10 | Se toma la categoría menos específica | CP-2250, 2251 |
| F11 | Sin las categorías de dos niveles abajo | CP-2250, 2252, 2253, 2260, 2261 |
| F12 | Sin las subcategorías | CP-2250, 2252, 2253, 2255, 2256, 2257, 2260, 2261 |
| F13 | Los fraccionados dados de baja también se cuentan | **Quitado**: el control se sacó del código (1213) |
| F14 | Disminuir también aumenta | CP-2254 |
| F15 | Las subcategorías nunca se ofrecen | CP-2250, 2251, 2256 |
| F16 | La categoría sin &quot;Todas&quot; | CP-2248, 2250 |
| F17 | Las marcas, modelos y tamaños dados de baja también se ofrecen | Sobrevive: **aceptado sin prueba** (1215) |
| F18 | La categoría ofrece también las subcategorías | CP-2248 |
| M01 | El precio se redondea hacia abajo | CP-2253 (paso nuevo) |
| M02 | El error del máximo no nombra el producto | CP-2255 |
| M03 | Los productos se bloquean sin un orden | Sobrevive: **equivalente** (1214) |
| M04 | Sin la transacción propia (todo o nada) | CP-2255 |
| M05 | Un precio que no se puede redondear no se informa | CP-2255 (paso nuevo) |
| A01 | La numeración avanza aunque el producto no cambie | Sobrevive: **aceptado sin prueba** (1220) |
| A02 | Sin el ajuste en el log | CP-2254, 2259 |
| A03 | Sin el porcentaje en el log | CP-2254, 2259 |
| A04 | Sin los fraccionados en el log | CP-2259 |
| A05 | El producto sin su nombre en el log | CP-2259 |
| V01 | Sin el control del permiso | CP-2249 |
| V02 | Aplica sin verificar la contraseña | CP-2256 |
| V03 | La confirmación sin los fraccionados | CP-2250 |
| V04 | Siempre se registra &quot;Aumento&quot; | CP-2254 (agregado nuevo) |
| V05 | No recarga la pantalla | CP-2253, 2257 |
| V06 | El error del máximo no se muestra | CP-2255 |
| V07 | La falla inesperada sin aviso | CP-2257 |
| V08 | &quot;Cancelar&quot; vuelve sin lo cargado | CP-2256 |
| V09 | La ventana no toma lo cargado al cambiar la categoría | Sobrevive: **aceptado sin prueba** (1219) |
| V10 | El éxito sin el mensaje | CP-2253, 2261 |
| T01 | El botón sin el control del permiso | CP-2249 |
| D01 | La notificación solo a quien hizo el cambio | CP-2260 |

## 2. Observaciones

- **F13: el control era redundante y se quitó** (respuesta 1213). Para contar los fraccionados se filtraba `baja=False`, pero el filtro no hace falta. Los fraccionados se cuentan sobre los paquetes alcanzados, que ya son solo los activos, y un fraccionado se da de baja junto con su paquete. El control se sacó de `PrecioEnMasaForm.fraccionados()`, y con eso el mutante desaparece.
- **M03 es equivalente y se mantiene** (respuesta 1214). Bloquear los productos ordenados por su número evita que dos modificaciones en masa simultáneas se bloqueen entre sí, cada una esperando un producto que tiene la otra. Una prueba con una sola conexión no puede provocar esa espera, así que el orden se deja aunque ninguna prueba lo distinga.
- **F17, V09 y A01 se aceptan sin prueba** (respuestas 1215, 1219 y 1220):
  - F17 cambia solo las opciones que ofrece la ventana, no los productos alcanzados.
  - V09 afecta solo la recarga de la ventana al elegir una categoría.
  - A01 solo pasa si un producto alcanzado no cambia de precio, algo muy poco probable.
- **Lo que mostró M01, M05 y V04 se cubrió con agregados a los casos** (respuestas 1216, 1217 y 1218):
  - CP-2253, paso 2: un aumento del 5 % donde la mitad del centavo sube.
  - CP-2255, paso 2: un porcentaje de 31 cifras, que da un precio imposible de redondear.
  - CP-2254: el log guarda &quot;Disminución&quot; y la notificación dice &quot;disminución&quot;.
- **D-1294** (respuesta 1221): el mensaje de éxito y la notificación cuentan los productos alcanzados, aunque alguno no cambie. No se prueba.
- **Después de los cambios**, en el proyecto: `pytest apps/inventario apps/auditoria apps/notificaciones apps/roles --create-db` da **1253 pasan y ninguna falla**. Son las 1252 de la fase verde más la ejecución nueva de CP-2255. Los hooks pasan. El código ya hacía lo que piden los agregados, así que no hubo fase roja.
