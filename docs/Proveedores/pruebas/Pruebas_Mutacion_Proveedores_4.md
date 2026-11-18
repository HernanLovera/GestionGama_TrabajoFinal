# Pruebas — Mutación 4 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | El paso 4: el catálogo de precios (D-825 a D-845): la lectura del archivo, su procesamiento, el alta y la modificación con el catálogo, el archivo temporal, el aviso del rechazo y la limpieza |
| **Pruebas** | `apps/proveedores/tests/test_catalogo.py` (CP-1485 a CP-1503 y CP-1518), `apps/proveedores/tests/test_vistas_catalogo.py` (CP-1504 a CP-1517), `test_vistas_abm.py` y `test_models.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_5.md](Pruebas_FVerde_Proveedores_5.md) |
| **Método** | 119 mutantes de la lectura (`catalogo.py`), el modelo, el formulario, la vista, las tareas y la ventana, en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. Entre ellos, sacar de a uno cada título aceptado de las columnas (C04 a C09). T16 (la programación de la limpieza, en una copia de `base.py`) se agregó al final, para CP-1503, el único caso que no tenía un mutante propio. Después de la primera corrida se agregaron las pruebas de D-845, aprobadas por el autor, y se volvieron a correr los sobrevivientes. |

---

## 1. Resultado

**Primera corrida: 94 de 119 detectados.** Sobrevivieron 25: C03, C15, C16, C19, C22, C25, C29, C37, M02, M16, F05, V11, V13, V21, V23, V24, V25, T04, T05, T06, T07, T08, T13, T15, P07.

**Con las pruebas de D-845: 116 de 119 detectados.** Quedan 3, por decisión del autor (sección 2). Todos los casos del paso (CP-1485 a CP-1518) tienen al menos un mutante propio que los hace fallar.

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| C01 | No controla la extensión | `catalogo.py` | CP-1487, CP-1508, CP-1517 |
| C02 | El máximo es 6 MB | `catalogo.py` | CP-1488 |
| C03 | Rechaza exactamente 5 MB | `catalogo.py` | CP-1488 (con las pruebas de D-845) |
| C04 | Sin el título Codigo | `catalogo.py` | CP-1485, CP-1486, CP-1487, CP-1490, CP-1491, CP-1492, CP-1493, CP-1494, CP-1495, CP-1496, CP-1497, CP-1498, CP-1499, CP-1500, CP-1501, CP-1505, CP-1506, CP-1507, CP-1508, CP-1510, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515, CP-1516, CP-1517 |
| C05 | Sin el título Codigo del producto | `catalogo.py` | CP-1485 |
| C06 | Sin el título Nombre | `catalogo.py` | CP-1485, CP-1486, CP-1487, CP-1490, CP-1491, CP-1492, CP-1493, CP-1494, CP-1495, CP-1496, CP-1497, CP-1498, CP-1499, CP-1500, CP-1501, CP-1505, CP-1506, CP-1507, CP-1508, CP-1510, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515, CP-1516, CP-1517 |
| C07 | Sin el título Nombre del producto | `catalogo.py` | CP-1485 |
| C08 | Sin el título Precio | `catalogo.py` | CP-1485, CP-1486, CP-1487, CP-1490, CP-1491, CP-1492, CP-1493, CP-1494, CP-1495, CP-1496, CP-1497, CP-1498, CP-1499, CP-1500, CP-1501, CP-1505, CP-1506, CP-1507, CP-1510, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515, CP-1516, CP-1517 |
| C09 | Sin el título Precio unitario | `catalogo.py` | CP-1485 |
| C10 | Los títulos distinguen tildes | `catalogo.py` | CP-1485, CP-1486, CP-1487, CP-1490, CP-1491, CP-1492, CP-1493, CP-1494, CP-1495, CP-1496, CP-1497, CP-1498, CP-1499, CP-1500, CP-1501, CP-1505, CP-1506, CP-1507, CP-1510, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515, CP-1516, CP-1517 |
| C11 | Los títulos distinguen mayúsculas | `catalogo.py` | CP-1485, CP-1486, CP-1487, CP-1490, CP-1491, CP-1492, CP-1493, CP-1494, CP-1495, CP-1496, CP-1497, CP-1498, CP-1499, CP-1500, CP-1501, CP-1505, CP-1506, CP-1507, CP-1508, CP-1510, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515, CP-1516, CP-1517 |
| C12 | Sin Windows-1252 | `catalogo.py` | CP-1486 |
| C13 | El .csv siempre separado por coma | `catalogo.py` | CP-1486 |
| C14 | El .csv siempre separado por punto y coma | `catalogo.py` | CP-1486 |
| C15 | El código numérico conserva el .0 | `catalogo.py` | **No** — equivalente (D-845) |
| C16 | Un valor lógico es un precio | `catalogo.py` | CP-1491 (con las pruebas de D-845) |
| C17 | 1.234,56 se lee mal | `catalogo.py` | CP-1486 |
| C18 | La coma decimal no se acepta | `catalogo.py` | CP-1486 |
| C19 | Infinito es un precio | `catalogo.py` | CP-1491 (con las pruebas de D-845) |
| C20 | El código admite 21 caracteres | `catalogo.py` | CP-1491 |
| C21 | El nombre admite 51 caracteres | `catalogo.py` | CP-1491 |
| C22 | El precio 0 se rechaza | `catalogo.py` | CP-1485 (con las pruebas de D-845) |
| C23 | Un precio negativo se acepta | `catalogo.py` | CP-1491 |
| C24 | Se aceptan tres decimales | `catalogo.py` | CP-1491 |
| C25 | El máximo del precio es mayor | `catalogo.py` | CP-1491 (con las pruebas de D-845) |
| C26 | Un código vacío no se informa | `catalogo.py` | CP-1491 |
| C27 | Sin precio se informa como no numérico | `catalogo.py` | CP-1491, CP-1493 |
| C28 | Un solo problema en plural | `catalogo.py` | CP-1490, CP-1492, CP-1508, CP-1517 |
| C29 | Diez problemas con el aviso de los primeros diez | `catalogo.py` | CP-1491, CP-1493 (con las pruebas de D-845) |
| C30 | Se muestran once problemas | `catalogo.py` | CP-1493 |
| C31 | Se muestran todos los problemas | `catalogo.py` | CP-1493 |
| C32 | Las filas vacías no se saltean | `catalogo.py` | CP-1485 |
| C33 | El código no pasa a mayúsculas | `catalogo.py` | CP-1485, CP-1492 |
| C34 | Los códigos repetidos no se informan | `catalogo.py` | CP-1492 |
| C35 | Sin productos no se rechaza | `catalogo.py` | CP-1490, CP-1500 |
| C36 | Las filas se cuentan desde 1 | `catalogo.py` | CP-1491, CP-1492, CP-1493 |
| C37 | Solo se informa la primera columna que falta | `catalogo.py` | CP-1490 (con las pruebas de D-845) |
| C38 | Un .xlsx dañado no se informa | `catalogo.py` | CP-1489, CP-1508, CP-1517 |
| C39 | La extensión distingue mayúsculas | `catalogo.py` | CP-1487 |
| C40 | Un texto que no es número no se informa | `catalogo.py` | CP-1491 |
| M01 | Un cambio de nombre cuenta como cambio de precio | `models.py` | CP-1495 |
| M02 | Sin cambios ignora los nombres | `models.py` | CP-1518 (con las pruebas de D-845) |
| M03 | Un catálogo sin cambios se guarda igual | `models.py` | CP-1496, CP-1515 |
| M04 | El nombre no se actualiza | `models.py` | CP-1495 |
| M05 | Solo se guarda el precio | `models.py` | CP-1495 |
| M06 | El archivo anterior sigue siendo el más reciente | `models.py` | CP-1495, CP-1498, CP-1500, CP-1501, CP-1514 |
| M07 | Otra huella | `models.py` | CP-1494 |
| M08 | La actualización no se anuncia | `models.py` | CP-1498, CP-1507, CP-1514 |
| M09 | El anuncio sin el responsable | `models.py` | CP-1498, CP-1507 |
| M10 | El alta no carga el catálogo | `models.py` | CP-1500, CP-1507, CP-1512, CP-1513 |
| M11 | El alta registra al proveedor aunque se rechace el catálogo | `models.py` | CP-1500, CP-1513 |
| M12 | La modificación no carga el catálogo | `models.py` | CP-1500, CP-1514 |
| M13 | La modificación se guarda aunque se rechace el catálogo | `models.py` | CP-1500 |
| M14 | El detalle dice nuevos en singular | `models.py` | CP-1498 |
| M15 | El detalle dice que ya no están en singular | `models.py` | CP-1498 |
| M16 | Otro detalle sin cambios | `models.py` | CP-1518 (con las pruebas de D-845) |
| M17 | El detalle sin los precios cambiados | `models.py` | CP-1498 |
| M18 | El resumen no cuenta los quitados | `models.py` | CP-1495, CP-1497, CP-1498, CP-1500, CP-1501, CP-1514 |
| F01 | Se aceptan dos archivos | `forms.py` | CP-1509 |
| F02 | El rechazo no queda registrado | `forms.py` | CP-1517 |
| F03 | La firma vence a las 6 horas | `forms.py` | CP-1512 |
| F04 | La firma no vence | `forms.py` | CP-1512 |
| F05 | Cualquier nombre de temporal | `forms.py` | CP-1512 (con las pruebas de D-845) |
| F06 | El temporal no se vuelve a leer | `forms.py` | CP-1515 |
| F07 | Sin la aclaración de opcional | `forms.py` | CP-1504, CP-1505 |
| F08 | El catálogo es obligatorio | `forms.py` | CP-1461, CP-1462, CP-1463, CP-1464, CP-1465, CP-1466, CP-1467, CP-1468, CP-1471, CP-1472, CP-1473, CP-1474, CP-1476, CP-1483, CP-1507, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515, CP-1516 |
| F09 | Otro mensaje del temporal | `forms.py` | CP-1512 |
| V01 | El temporal con otro nombre | `proveedores.py` | CP-1507, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515 |
| V02 | El temporal no se borra | `proveedores.py` | CP-1507, CP-1511, CP-1514 |
| V03 | Aceptar el alta no borra el temporal | `proveedores.py` | CP-1507 |
| V04 | Aceptar la modificación no borra el temporal | `proveedores.py` | CP-1514 |
| V05 | Cancelar no borra el temporal | `proveedores.py` | CP-1511 |
| V06 | La modificación no avisa el rechazo | `proveedores.py` | CP-1517 |
| V07 | El rechazo nombra al proveedor con el nombre escrito | `proveedores.py` | CP-1517 |
| V08 | El alta avisa el rechazo | `proveedores.py` | CP-1508 |
| V09 | El aviso del rechazo sin el usuario | `proveedores.py` | CP-1517 |
| V10 | Otro texto sin cambios en la confirmación | `proveedores.py` | CP-1515 |
| V11 | La confirmación dice nuevos en singular | `proveedores.py` | CP-1506 (con las pruebas de D-845) |
| V12 | La confirmación dice que ya no están en singular | `proveedores.py` | CP-1514 |
| V13 | La confirmación dice productos en singular | `proveedores.py` | CP-1506 (con las pruebas de D-845) |
| V14 | La confirmación sin el detalle | `proveedores.py` | CP-1506, CP-1514 |
| V15 | La confirmación sin los precios cambiados | `proveedores.py` | CP-1514 |
| V16 | La confirmación no lleva el temporal | `proveedores.py` | CP-1506, CP-1507, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515 |
| V17 | La confirmación sin el resumen | `proveedores.py` | CP-1506, CP-1514, CP-1515 |
| V18 | Aceptar el alta sin el catálogo | `proveedores.py` | CP-1507, CP-1512, CP-1513 |
| V19 | Aceptar la modificación sin el catálogo | `proveedores.py` | CP-1514 |
| V20 | El alta sin el responsable | `proveedores.py` | CP-1507 |
| V21 | La modificación sin el responsable | `proveedores.py` | CP-1514 (con las pruebas de D-845) |
| V22 | El éxito sin el aviso de catálogo sin cambios | `proveedores.py` | CP-1515 |
| V23 | Todo catálogo de la modificación es sin cambios | `proveedores.py` | CP-1514 (con las pruebas de D-845) |
| V24 | Cancelar muestra el error del temporal | `proveedores.py` | CP-1511 (con las pruebas de D-845) |
| V25 | El catálogo actual no es el más reciente | `proveedores.py` | CP-1505 (con las pruebas de D-845) |
| V26 | La modificación no muestra el catálogo actual | `proveedores.py` | CP-1505 |
| V27 | Aceptar la modificación sin el archivo | `proveedores.py` | CP-1514, CP-1515, CP-1517 |
| V28 | Aceptar el alta sin el archivo | `proveedores.py` | CP-1506, CP-1507, CP-1508, CP-1509, CP-1512, CP-1513 |
| V29 | El temporal se guarda sin volver al inicio | `proveedores.py` | CP-1507, CP-1511, CP-1512, CP-1513, CP-1514, CP-1515 |
| T01 | El asunto sin el proveedor | `tasks.py` | CP-1517 |
| T02 | Los problemas sin guion | `tasks.py` | CP-1517 |
| T03 | Otra firma del correo | `tasks.py` | CP-1517 |
| T04 | El correo a todos los usuarios | `tasks.py` | CP-1517 (con las pruebas de D-845) |
| T05 | El correo a cualquier usuario | `tasks.py` | CP-1517 (con las pruebas de D-845) |
| T06 | Sin gerente falla | `tasks.py` | CP-1517 (con las pruebas de D-845) |
| T07 | Un correo fallido corta la tarea | `tasks.py` | CP-1517 (con las pruebas de D-845) |
| T08 | La limpieza borra los de más de 12 horas | `tasks.py` | CP-1502 (con las pruebas de D-845) |
| T09 | La limpieza borra todo | `tasks.py` | CP-1502 |
| T10 | La limpieza sin la carpeta falla | `tasks.py` | CP-1502 |
| T11 | El aviso del rechazo para todos | `tasks.py` | CP-1517 |
| T12 | El aviso sin el nombre del archivo | `tasks.py` | CP-1517 |
| T13 | Si no se puede pedir el correo, falla | `tasks.py` | **No** — sin prueba, por decisión del autor (D-845) |
| T14 | Otro nombre de la operación | `tasks.py` | CP-1517 |
| T15 | La limpieza borra también las carpetas | `tasks.py` | **No** — sin prueba, por decisión del autor (D-845) |
| P01 | El campo acepta cualquier archivo | `_modal_proveedor.html` | CP-1504 |
| P02 | El formulario no envía el archivo | `_modal_proveedor.html` | CP-1504 |
| P03 | Otro texto sin catálogo | `_modal_proveedor.html` | CP-1505 |
| P04 | La fecha del catálogo actual en otro formato | `_modal_proveedor.html` | CP-1505 |
| P05 | Sin la ayuda del formato | `_modal_proveedor.html` | CP-1504 |
| P06 | Sin el texto de arrastrar | `_modal_proveedor.html` | CP-1504 |
| P07 | El campo de texto incluye el catálogo | `_modal_proveedor.html` | CP-1504 (con las pruebas de D-845) |
| T16 | La limpieza programada a la 1:00 | `base.py` | CP-1503 |

## 2. Los mutantes que sobreviven

- **C15 (un código numérico conserva el .0).** Excel guarda un código como 1001 sin decimales, y openpyxl lee incluso un 1001.0 escrito por la prueba como el entero 1001: con un .xlsx armado en la prueba no se puede provocar. Se toma como equivalente (decisión del autor). CP-1485 paso 5 verifica igual el código numérico.
- **T13 (si no se puede pedir el correo en segundo plano, el aviso falla).** Provocarlo exige simular la cola de tareas (Redis caído); queda sin prueba, por decisión del autor.
- **T15 (la limpieza borra también las carpetas).** El sistema nunca crea carpetas dentro de los temporales; queda sin prueba, por decisión del autor.

## 3. Observaciones

- **Las pruebas agregadas (D-845)** son pasos nuevos en CP-1485, CP-1488, CP-1490, CP-1491, CP-1493, CP-1502, CP-1504 a CP-1506, CP-1511, CP-1512, CP-1514 y CP-1517, y el caso nuevo CP-1518 (un catálogo que solo cambia nombres). Pasan con el código implementado: no hubo que cambiar el código.
- **T06 (sin un gerente activo, la tarea no se detiene antes).** Sobrevivió también a la primera versión de CP-1517 paso 4: sin gerente, el error queda dentro del `try` del envío y solo se registra en el log. El autor aprobó verificar que no se registre un error (`caplog`), y con eso se detecta.
- **T07 (un correo fallido corta la tarea)** se detecta llamando a la tarea directamente: en las pruebas, Celery corre las tareas en el momento y guarda su error sin lanzarlo, así que desde la ventana no se vería.
- **F05 (cualquier nombre de temporal)** lo detecta una referencia con la firma correcta que apunta a `../catalogos/`: con el mutante se registra el proveedor con ese archivo y, al terminar, se borra el catálogo guardado.
- El fin de línea de los archivos de la copia cambia al restaurarlos; el contenido es el mismo. El proyecto no se toca.
