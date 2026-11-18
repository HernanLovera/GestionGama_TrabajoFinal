# Pruebas — Mutación 1 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | El paso 1: el modelo del módulo (D-766 a D-797) |
| **Pruebas** | `apps/proveedores/tests/test_models.py` (CP-1386 a CP-1410) y `apps/proveedores/tests/test_tablas.py` (CP-1411 a CP-1438) |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_1.md](Pruebas_FVerde_Proveedores_1.md) |
| **Método** | 88 mutantes de `apps/proveedores/models.py`, en una copia del proyecto. Cada uno se aplica (si cambia la base, se regenera la migración en la copia), se corren las pruebas de proveedores y se restaura. Los mutantes M01 a M82 se pensaron desde las reglas del modelo; M83 a M88 se agregaron después, para los seis casos que no tenían un mutante propio (CP-1386, CP-1392, CP-1395, CP-1397, CP-1399 y CP-1435). |

---

## 1. Resultado

**Primera ejecución (M01 a M82): 76 de 82 detectados.** Después del cierre aprobado por el autor (D-797, 14/11/2026): **87 de 88**. M52 queda como equivalente.

**Los 53 casos del paso tienen al menos un mutante propio que los hace fallar.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| M01 | Nombre de hasta 51 | CP-1390, CP-1401 |
| M02 | El correo acepta localhost | CP-1393 |
| M03 | El correo acepta una IP entre corchetes | CP-1393 |
| M04 | Correo de hasta 81 | CP-1393 |
| M05 | Teléfono de hasta 16 dígitos | CP-1391 |
| M06 | Teléfono desde 9 dígitos | CP-1391 |
| M07 | El teléfono largo informa también el tope | CP-1391, CP-1401 |
| M08 | Dirección de hasta 81 | CP-1394, CP-1401 |
| M09 | El correo repetido no aclara la baja | CP-1396 |
| M10 | El correo repetido se busca distinguiendo mayúsculas | CP-1396, CP-1398 |
| M11 | El alta no quita los espacios del nombre | CP-1388, CP-1389, CP-1390 |
| M12 | El alta no quita los espacios del correo | CP-1388, CP-1389, CP-1396 |
| M13 | El alta no quita los espacios de la dirección | CP-1387, CP-1388, CP-1394 |
| M14 | El alta no quita los espacios del teléfono | CP-1387, CP-1388 |
| M15 | El alta no revalida si la base rechaza | CP-1398 |
| M16 | La modificación no bloquea | CP-1409 |
| M17 | La modificación no controla el estado | CP-1402, CP-1409 |
| M18 | La modificación inválida no restaura el proveedor | CP-1401 |
| M19 | La modificación no quita los espacios del nombre | CP-1400 |
| M20 | Consultas pendientes de cualquier estado | CP-1403, CP-1404, CP-1406 |
| M21 | Consultas pendientes en orden inverso | CP-1403, CP-1406 |
| M22 | La baja no mira los pedidos | CP-1404, CP-1405, CP-1407 |
| M23 | La baja no mira las consultas | CP-1406, CP-1407 |
| M24 | Primero las consultas y después los pedidos | CP-1407 |
| M25 | La baja no bloquea | CP-1409 |
| M26 | Se da de baja un proveedor ya dado de baja | CP-1402, CP-1408, CP-1409 |
| M27 | La baja no se guarda | CP-1404, CP-1409 |
| M28 | Sin la unicidad del correo en la base | CP-1396, CP-1398, CP-1410 |
| M29 | La unicidad del correo distingue mayúsculas | CP-1396, CP-1398, CP-1410 |
| M30 | Código CON con siete dígitos en la validación | CP-1413 |
| M31 | Sin el formato del código en la base | CP-1413 |
| M32 | Código de consulta no único | CP-1414 |
| M33 | Automática con mensaje sin error | CP-1416 |
| M34 | Manual sin usuario sin error | CP-1415 |
| M35 | Manual sin mensaje sin error | CP-1416 |
| M36 | Sin la restricción del usuario en la base | CP-1415 |
| M37 | Sin la restricción del mensaje en la base | CP-1416 |
| M38 | El vencimiento no se controla en la validación | CP-1417 |
| M39 | El vencimiento no se controla en la base | CP-1417 |
| M40 | El plazo es de 47 horas | CP-1403, CP-1404, CP-1406, CP-1407, CP-1411, CP-1412, CP-1413, CP-1414, CP-1415, CP-1416, CP-1417, CP-1418, CP-1419, CP-1420, CP-1421, CP-1422, CP-1423, CP-1424, CP-1425, CP-1426, CP-1427, CP-1428, CP-1429, CP-1430, CP-1438 |
| M41 | Estado de la consulta sin la restricción de la base | CP-1418 |
| M42 | Estado de la consulta con la opción Cancelada | CP-1418 |
| M43 | Mensaje de hasta 201 | CP-1412 |
| M44 | Sin la unicidad proveedor y consulta | CP-1421 |
| M45 | Código del enlace no único | CP-1422 |
| M46 | Respondida sin fecha sin error | CP-1423 |
| M47 | Pendiente con fecha sin error | CP-1423 |
| M48 | Pendiente con precio sin error | CP-1423 |
| M49 | Sin la restricción de los datos según el estado | CP-1423 |
| M50 | Precio total negativo en la validación | CP-1425 |
| M51 | Precio total negativo en la base | CP-1425 |
| M52 | Estado de la respuesta sin la restricción de la base | **Sobrevivió**; equivalente (D-797) |
| M53 | Cantidad 0 en la validación | CP-1428 |
| M54 | Cantidad 0 en la base | CP-1428 |
| M55 | Sin la unicidad respuesta y producto | CP-1429 |
| M56 | Disponible sin precio sin error | CP-1430 |
| M57 | No disponible con precio sin error | CP-1430 |
| M58 | Sin responder con precio sin error | CP-1430 |
| M59 | Sin los controles de vacío en la restricción de los precios | CP-1430 |
| M60 | Precio unitario del item 0 en la validación | CP-1430 |
| M61 | Precio del item 0 en la base | CP-1430 |
| M62 | Varios catálogos por proveedor | CP-1431 |
| M63 | Código del catálogo repetido | CP-1434 |
| M64 | Item del catálogo sin precio | CP-1432 |
| M65 | Precio del catálogo negativo en la validación | CP-1433 |
| M66 | Precio del catálogo negativo en la base | CP-1433 |
| M67 | Código del catálogo de hasta 21 | CP-1432 |
| M68 | Nombre del catálogo de hasta 51 | CP-1432 |
| M69 | Nombre del catálogo obligatorio | CP-1432 |
| M70 | Varios archivos más recientes | CP-1437 |
| M71 | Un solo archivo por proveedor | CP-1437 |
| M72 | Sin el control del largo de la ruta | CP-1436 |
| M73 | Nombre del archivo de hasta 101 | CP-1436 |
| M74 | Huella de hasta 71 | CP-1436 |
| M75 | Se borra el proveedor de una respuesta | **Sobrevivió**; CP-1438 rehecho (D-797) |
| M76 | Se borra la consulta de una respuesta | **Sobrevivió**; CP-1438 rehecho (D-797) |
| M77 | Se borra la respuesta de un item | CP-1438 |
| M78 | Se borra el producto de un item | CP-1438 |
| M79 | Se borra el usuario de una consulta | **Sobrevivió**; CP-1438 rehecho (D-797) |
| M80 | Se borra el proveedor de un catálogo | **Sobrevivió**; CP-1438 rehecho (D-797) |
| M81 | Se borra el catálogo de un item | CP-1438 |
| M82 | Se borra el proveedor de un archivo | **Sobrevivió**; CP-1438 rehecho (D-797) |
| M83 | El alta no devuelve el proveedor | CP-1386, CP-1387, CP-1388, CP-1390, CP-1391, CP-1392, CP-1393, CP-1394, CP-1397 |
| M84 | El correo se guarda en minúsculas | CP-1392 |
| M85 | Se informa solo el primer error | CP-1395 |
| M86 | El nombre es único | CP-1391, CP-1392, CP-1393, CP-1394, CP-1397, CP-1410 |
| M87 | La modificación no guarda la dirección | CP-1399, CP-1400 |
| M88 | La subida guarda solo la fecha | CP-1435 |

## 2. Los huecos y cómo se cerraron

- **M75, M76, M79, M80 y M82 (los borrados).** CP-1438 armaba todos los datos juntos y borraba cada uno: siempre había otra relación protegida que impedía el borrado, así que no se notaba que una relación lo permitiera (por ejemplo, el proveedor de una respuesta también tenía su catálogo y su archivo). CP-1438 se rehízo en ocho casos, uno por relación, cada uno con solo el dato que se borra y el único que lo usa (D-797). Verificado en la copia: los ocho pasan con el código del proyecto y cada mutante de borrado (M75 a M82) hace fallar el suyo.
- **M52 (la restricción de los estados de la respuesta).** Equivalente: la restricción de los datos según el estado ya admite solo &quot;Pendiente&quot; y &quot;Respondida&quot;, así que cualquier otro estado lo rechaza igual la base. Se mantiene, como todas las tablas con estado (D-797).
- **Casos sin mutante propio.** Con M01 a M82, seis casos de comportamiento correcto no tenían un mutante que los hiciera fallar. Se agregaron M83 a M88 (el alta que no devuelve el proveedor, el correo guardado en minúsculas, un solo error informado, el nombre único, la modificación que no guarda la dirección, la subida con solo la fecha): todos se detectan.

## 3. Después de los cierres

En el proyecto, `pytest apps/proveedores`: **169 pasan** ([fase verde 2](Pruebas_FVerde_Proveedores_2.md)). El cambio solo toca las pruebas.
