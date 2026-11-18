# Pruebas — Fase roja 2 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 1, el modelo del módulo (D-766, D-795) |
| **Pruebas** | `apps/proveedores/tests/test_models.py` (CP-1386 a CP-1410) y `apps/proveedores/tests/test_tablas.py` (CP-1411 a CP-1438) |
| **Documento de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_1.md](Pruebas_FRoja_Proveedores_1.md) |
| **Cambios en el proyecto** | Solo la corrección de las ayudas de `conftest.py` (sección 2), aprobada por el autor (14/11/2026). El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto:

- `apps/proveedores/models.py` se reemplazó por un **esqueleto**: las siete clases (`Proveedor`, `Consulta`, `RespuestaProveedor`, `ItemConsulta`, `CatalogoPrecios`, `ItemCatalogoPrecios`, `ArchivoExcel`) con los atributos del modelo relacional y los agregados de D-778 a D-793, con sus tipos, sin ninguna regla: todo opcional, textos sin largo, sin opciones, validaciones ni restricciones, relaciones que se borran en cascada, sin las operaciones de `Proveedor` (`crear`, `modificar`, `consultas_pendientes`, `dar_baja`) y sin el punto de contacto con pedidos;
- se generó la migración de la app.

Es el estado inicial de TDD: las pruebas encuentran lo que tienen que ejercitar, pero nada de lo que exigen.

**Ejecución** (en la copia, con una base de prueba propia): `pytest apps/proveedores --create-db`.

## 2. Corrección de las pruebas antes de esta ejecución

En una primera ejecución, 9 casos fallaban por un error de la prueba y no del sistema: al pasar un dato con el mismo nombre que el primer dato de la ayuda que arma los datos válidos (por ejemplo, una consulta automática con `usuario=None`, o una respuesta con `proveedor=None`), el dato llegaba dos veces (`TypeError: datos_consulta() got multiple values for argument 'usuario'`). Se corrigió marcando como posicionales los primeros datos de las cinco ayudas de `conftest.py` (`datos_consulta(usuario, /, numero=1, **cambios)` y las demás): así el cambio reemplaza al dato. No cambia lo que verifican. Es el mismo error que se corrigió en la fase roja 2 de ventas.

## 3. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **162** (53 CP) |
| Fallaron | **123** |
| Pasaron | **39** |

**Las 123 que fallan** lo hacen por lo que falta:

| Falla | Ejecuciones |
|---|---|
| `Proveedor.crear` no existe | 37 |
| `proveedor.modificar` no existe | 8 |
| `proveedor.consultas_pendientes` no existe | 1 |
| El punto de contacto `pedidos_pendientes_del_proveedor` no existe (la baja, CP-1404 a CP-1409) | 7 |
| La validación no informa el error (`DID NOT RAISE ValidationError`) | 64 |
| La base acepta el dato (`DID NOT RAISE IntegrityError`) | 5 |
| El borrado no se impide (`DID NOT RAISE ProtectedError`) | 1 |

Ninguna falla por un error de las pruebas.

**Las 39 que pasan, y por qué está bien:**

- **31 verifican que una tabla guarde lo que recibe o que acepte valores válidos o límite** (los &quot;guarda sus datos&quot; de CP-1411, CP-1419, CP-1426, CP-1431, CP-1432 y CP-1435; los valores válidos de CP-1412, CP-1413, CP-1415, CP-1417, CP-1418, CP-1424, CP-1425, CP-1428, CP-1430, CP-1432, CP-1433 y CP-1436): el esqueleto ya tiene los atributos.
- **1 verifica que algo no esté restringido:** CP-1410 paso 2 (el nombre y el teléfono no son únicos en la base).
- **7 son rechazos que ya resuelve el tipo de la columna**, que es el del modelo relacional: un precio con tres decimales o de más de diez dígitos en un `number(10,2)` (CP-1425 pasos 2 y 3, CP-1430 pasos 8 y 9, CP-1433 pasos 2 y 3) y una cantidad 2,5 en una columna entera (CP-1428 paso 5). Como CP-572 en la fase roja 2 de ventas.

## 4. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1386 | `TestAltaDeProveedor::test_alta_con_datos_validos` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1387 | `TestAltaDeProveedor::test_alta_sin_telefono_ni_direccion[solo-espacios]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1387 | `TestAltaDeProveedor::test_alta_sin_telefono_ni_direccion[vacios]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1388 | `TestAltaDeProveedor::test_se_quitan_los_espacios_de_los_extremos` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[solo-espacios-correo]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[solo-espacios-nombre]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[vacio-correo]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[vacio-nombre]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1390 | `TestAltaDeProveedor::test_largo_maximo_del_nombre` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1390 | `TestAltaDeProveedor::test_nombres_admitidos` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[+543874123456]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387 4123456]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387-4123456]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387412345678901234567]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387412345]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[5438741234567890]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[\u0663\u0668\u0667\u0664\u0661\u0662\u0663\u0664\u0665\u0666]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1391 | `TestAltaDeProveedor::test_telefono_valido` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1392 | `TestAltaDeProveedor::test_correos_validos` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[@perez.com.ar]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas perez@perez.com.ar]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@[192.168.0.1]]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@localhost]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@pe\nrez.com.ar]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@perez]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventasperez.com.ar]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1393 | `TestAltaDeProveedor::test_largo_maximo_del_correo` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1394 | `TestAltaDeProveedor::test_largo_maximo_de_la_direccion` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1395 | `TestAltaDeProveedor::test_varios_errores_a_la_vez` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[ ventas@perez.com.ar -Ya existe un proveedor con ese correo: "Distribuidora P\xe9rez S.R.L.".]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[Pedidos@Gomez.com-Ya existe un proveedor con ese correo: "Ferretera G\xf3mez" (dado de baja).]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[VENTAS@Perez.com.AR-Ya existe un proveedor con ese correo: "Distribuidora P\xe9rez S.R.L.".]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[pedidos@gomez.com-Ya existe un proveedor con ese correo: "Ferretera G\xf3mez" (dado de baja).]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[ventas@perez.com.ar-Ya existe un proveedor con ese correo: "Distribuidora P\xe9rez S.R.L.".]` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1397 | `TestAltaDeProveedor::test_nombre_telefono_y_direccion_repetidos` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1398 | `TestAltasSimultaneas::test_dos_altas_con_el_mismo_correo` | FALLÓ | `AttributeError: type object 'Proveedor' has no attribute 'crear'. Did you mean: 'clean'?` |
| CP-1399 | `TestModificacionDeProveedor::test_modificar_con_datos_validos` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1400 | `TestModificacionDeProveedor::test_quitar_telefono_y_direccion` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[direccion-ddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd-La direcci\xf3n no puede superar los 80 caracteres.]` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[nombre--El nombre es obligatorio.]` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[nombre-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa-El nombre no puede superar los 50 caracteres.]` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[telefono-387-412-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[telefono-387412345678901234567-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1402 | `TestModificacionDeProveedor::test_no_se_modifica_un_proveedor_dado_de_baja` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'modificar'` |
| CP-1403 | `TestBajaDeProveedor::test_consultas_pendientes_del_proveedor` | FALLÓ | `AttributeError: 'Proveedor' object has no attribute 'consultas_pendientes'` |
| CP-1404 | `TestBajaDeProveedor::test_dar_de_baja_un_proveedor` | FALLÓ | `AttributeError: <module 'apps.proveedores.models'> does not have the attribute 'pedidos_pendientes_del_proveedor'` |
| CP-1405 | `TestBajaDeProveedor::test_la_baja_se_rechaza_con_pedidos_pendientes` | FALLÓ | `AttributeError: <module 'apps.proveedores.models'> does not have the attribute 'pedidos_pendientes_del_proveedor'` |
| CP-1406 | `TestBajaDeProveedor::test_la_baja_se_rechaza_con_consultas_pendientes` | FALLÓ | `AttributeError: <module 'apps.proveedores.models'> does not have the attribute 'pedidos_pendientes_del_proveedor'` |
| CP-1407 | `TestBajaDeProveedor::test_la_baja_se_rechaza_con_pedidos_y_consultas_pendientes` | FALLÓ | `AttributeError: <module 'apps.proveedores.models'> does not have the attribute 'pedidos_pendientes_del_proveedor'` |
| CP-1408 | `TestBajaDeProveedor::test_dar_de_baja_un_proveedor_ya_dado_de_baja` | FALLÓ | `AttributeError: <module 'apps.proveedores.models'> does not have the attribute 'pedidos_pendientes_del_proveedor'` |
| CP-1409 | `TestOperacionesSimultaneas::test_la_segunda_operacion_espera_y_ve_la_baja[baja]` | FALLÓ | `AttributeError: <module 'apps.proveedores.models'> does not have the attribute 'pedidos_pendientes_del_proveedor'` |
| CP-1409 | `TestOperacionesSimultaneas::test_la_segunda_operacion_espera_y_ve_la_baja[modificacion]` | FALLÓ | `AttributeError: <module 'apps.proveedores.models'> does not have the attribute 'pedidos_pendientes_del_proveedor'` |
| CP-1410 | `TestIntegridad::test_el_correo_es_unico_en_la_base[VENTAS@PEREZ.COM.AR]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-1410 | `TestIntegridad::test_el_correo_es_unico_en_la_base[ventas@perez.com.ar]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-1410 | `TestIntegridad::test_nombre_y_telefono_no_son_unicos_en_la_base` | PASÓ | — |
| CP-1411 | `TestConsulta::test_guarda_sus_datos` | PASÓ | — |
| CP-1411 | `TestConsulta::test_guarda_una_automatica` | PASÓ | — |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios0-cod_consulta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios1-fecha_hora_creacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios2-fecha_hora_expiracion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios3-estado]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios4-cod_consulta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios5-mensaje]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1412 | `TestConsulta::test_mensaje_de_200` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_invalido[CON-000000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1413 | `TestConsulta::test_codigo_invalido[CON-0000000A]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1413 | `TestConsulta::test_codigo_invalido[CON-1]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1413 | `TestConsulta::test_codigo_invalido[PED-00000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1413 | `TestConsulta::test_codigo_invalido[con-00000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1413 | `TestConsulta::test_codigo_invalido[hola]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1413 | `TestConsulta::test_codigo_valido[CON-00000001]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_valido[CON-99999999]` | PASÓ | — |
| CP-1414 | `TestConsulta::test_codigo_unico` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1415 | `TestConsulta::test_la_automatica_no_tiene_usuario` | PASÓ | — |
| CP-1415 | `TestConsulta::test_la_manual_tiene_usuario` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1416 | `TestConsulta::test_la_automatica_no_tiene_mensaje` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1416 | `TestConsulta::test_la_manual_tiene_mensaje` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1417 | `TestConsulta::test_vencimiento_a_las_48_horas` | PASÓ | — |
| CP-1417 | `TestConsulta::test_vencimiento_distinto_de_48_horas[47h59]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1417 | `TestConsulta::test_vencimiento_distinto_de_48_horas[48h01]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1417 | `TestConsulta::test_vencimiento_distinto_de_48_horas[sin_plazo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1418 | `TestConsulta::test_estado_invalido[Cancelada]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1418 | `TestConsulta::test_estado_invalido[Respondida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1418 | `TestConsulta::test_estados_validos[Finalizada]` | PASÓ | — |
| CP-1418 | `TestConsulta::test_estados_validos[Pendiente]` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_sus_datos` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_una_no_enviada` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_una_respondida` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_una_respondida_sin_oferta` | PASÓ | — |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios0-proveedor]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios1-consulta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios2-estado]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios3-codigo_enlace]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios4-codigo_enlace]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1421 | `TestRespuestaProveedor::test_un_proveedor_por_consulta` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1422 | `TestRespuestaProveedor::test_codigo_del_enlace_unico` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1423 | `TestRespuestaProveedor::test_datos_segun_el_estado[pendiente_con_fecha]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1423 | `TestRespuestaProveedor::test_datos_segun_el_estado[pendiente_con_precio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1423 | `TestRespuestaProveedor::test_datos_segun_el_estado[respondida_sin_fecha]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1424 | `TestRespuestaProveedor::test_estado_invalido[Finalizada]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1424 | `TestRespuestaProveedor::test_estado_invalido[Rechazada]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1424 | `TestRespuestaProveedor::test_estados_validos[pendiente]` | PASÓ | — |
| CP-1424 | `TestRespuestaProveedor::test_estados_validos[respondida]` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_invalido[-0.01]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_invalido[100000000.00]` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_invalido[1500.001]` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_maximo` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_negativo_en_la_base` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-1426 | `TestItemConsulta::test_guarda_sus_datos` | PASÓ | — |
| CP-1426 | `TestItemConsulta::test_guarda_uno_disponible` | PASÓ | — |
| CP-1426 | `TestItemConsulta::test_guarda_uno_no_disponible` | PASÓ | — |
| CP-1427 | `TestItemConsulta::test_datos_obligatorios[cambios0-respuesta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1427 | `TestItemConsulta::test_datos_obligatorios[cambios1-producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1427 | `TestItemConsulta::test_datos_obligatorios[cambios2-cant_solicitada]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1428 | `TestItemConsulta::test_cantidad_con_decimales` | PASÓ | — |
| CP-1428 | `TestItemConsulta::test_cantidad_invalida[-1]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1428 | `TestItemConsulta::test_cantidad_invalida[0]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1428 | `TestItemConsulta::test_cantidad_minima` | PASÓ | — |
| CP-1429 | `TestItemConsulta::test_un_producto_por_respuesta` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precio_con_decimales_o_largo_invalido[mas_del_maximo]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precio_con_decimales_o_largo_invalido[tres_decimales]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_precio_total_negativo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_precio_unit_cero]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_sin_precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_sin_precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[no_disponible_con_precios]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[sin_responder_con_precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[sin_responder_con_precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1430 | `TestItemConsulta::test_precios_validos[disponible]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_validos[limites]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_validos[no_disponible]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_validos[sin_responder]` | PASÓ | — |
| CP-1431 | `TestCatalogoDePrecios::test_guarda_sus_datos` | PASÓ | — |
| CP-1431 | `TestCatalogoDePrecios::test_un_catalogo_por_proveedor` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios0-catalogo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios1-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios2-precio_compra]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios3-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios4-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 | `TestCatalogoDePrecios::test_item_guarda_sus_datos` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_largos_maximos_y_sin_nombre` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_sin_precio_en_la_base` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_invalido[-0.01]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_invalido[100000000.00]` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_invalido[950.001]` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_negativo_en_la_base` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-1433 | `TestCatalogoDePrecios::test_item_precios_limite_validos[0.00]` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precios_limite_validos[99999999.99]` | PASÓ | — |
| CP-1434 | `TestCatalogoDePrecios::test_codigo_unico_en_cada_catalogo` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1435 | `TestArchivoDelCatalogo::test_guarda_sus_datos` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios0-proveedor]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios1-archivo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios2-nombre_archivo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios3-hash_sha256]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios4-fecha_subida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios5-archivo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios6-nombre_archivo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios7-hash_sha256]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1436 | `TestArchivoDelCatalogo::test_largos_maximos` | PASÓ | — |
| CP-1437 | `TestArchivoDelCatalogo::test_un_solo_archivo_mas_reciente_por_proveedor` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
