# Pruebas — Fase roja 19 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 16/10/2026 |
| **Nombre anterior** | `Pruebas_FRoja_Inventario_3.md` (hasta el 16/10/2026) |
| **Módulo** | Gestión de inventario (pantallas): paso 1, clasificaciones (CU-07 a CU-14), con el anuncio de operaciones (RNF-10) y los permisos (DEP-08) |
| **Pruebas** | `apps/inventario/tests/test_vistas_clasificaciones.py`, `apps/comun/tests/test_operaciones.py`, `apps/usuarios/tests/test_servicios.py`: los 102 casos nuevos (CP-128 a CP-151) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Fase roja anterior** | [Pruebas_FRoja_Inventario_18.md](Pruebas_FRoja_Inventario_18.md) (fase roja retroactiva del modelo: 276 de 292 casos fallan con una pieza vacía de su regla; los 16 restantes, con mutación) |
| **Cambios en el proyecto** | Ninguno para esta verificación (se hizo sobre una copia). En el proyecto ya están las pruebas y sus piezas vacías. |

Este documento incluye **solo las pruebas nuevas** (las del modelo ya tienen su fase roja en la fase roja 18).

> **Por qué se hizo sobre una copia.** El paso 1 adapta pantallas que ya existían: la lista y el alta de clasificaciones tenían una implementación anterior. Para ver cada prueba fallar como al empezar con TDD, también se vació esa implementación anterior (igual que en la fase roja retroactiva del modelo). Como esas vistas se reemplazan en la implementación, se vaciaron en una copia del proyecto y no en el proyecto.

---

## 1. Objetivo y método

**Qué es la fase roja.** En TDD, cada prueba se ejecuta antes de escribir el código y debe fallar porque la funcionalidad todavía no existe, con el error que corresponde a lo que verifica.

**Estado inicial del paso 1.** Todas las operaciones del sistema que ejercitan las pruebas nuevas quedan **vacías a la vez**, con su nombre y su firma, pero sin lógica:

| Pieza | Qué es | Archivo | Cómo queda |
|---|---|---|---|
| P1 | `ejecutar_operacion()` | `apps/comun/operaciones.py` | Ya vacía en el proyecto (sin cuerpo: devuelve `None`). |
| P2 | `tiene_permiso()` | `apps/usuarios/servicios.py` | Ya vacía en el proyecto (sin cuerpo: devuelve `None`). |
| P3 | `gestionar_clasificaciones` | `views/clasificaciones.py` | **Implementación anterior vaciada en la copia**, incluido su control de sesión: devuelve una respuesta vacía. |
| P4 | `crear_clasificacion` | `views/clasificaciones.py` | **Implementación anterior vaciada en la copia**, incluido su control de sesión: devuelve una respuesta vacía. |
| P5 | `solicitar_baja_clasificacion` | `views/clasificaciones.py` | Ya vacía en el proyecto (devuelve una respuesta vacía). |
| P6 | `confirmar_baja_clasificacion` | `views/clasificaciones.py` | Ya vacía en el proyecto (devuelve una respuesta vacía). |

Se mantienen la señal `operacion_realizada` y las URL: son la interfaz acordada (como el nombre y la firma de un método), no la lógica. Las plantillas y los formularios quedan, pero ninguna pieza vacía los usa.

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja3`): `pytest apps/comun apps/usuarios/tests/test_servicios.py apps/inventario/tests/test_vistas_clasificaciones.py --no-migrations --create-db`.

**Por qué todas las piezas a la vez y no una por vez.** En la fase roja retroactiva del modelo se vació una pieza por vez porque el resto estaba implementado. En el paso 1 la funcionalidad nueva todavía no está implementada, así que el estado inicial es justamente que no exista ninguna pieza. La verificación de cada regla por separado (romper una regla con el resto implementado) se hará por mutación, después de implementar.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **102** (24 CP) |
| Fallaron | **102** |
| Pasaron | **0** |
| Casos que fallan por su regla | **102** (sección 5.1) |

---

## 3. Resultado por caso de prueba

Cada caso, con las piezas de su regla (las que ejercita) y el error con el que falló.

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-128 | `test_exito_devuelve_el_resultado_y_lo_anuncia` | `ejecutar_operacion()` | FALLÓ | `AssertionError`: assert None == 'marca Bosch' |
| CP-129 | `test_datos_invalidos_no_se_anuncian` | `ejecutar_operacion()` | FALLÓ | `Failed`: DID NOT RAISE ValidationError |
| CP-130 | `test_falla_inesperada_se_anuncia_y_se_registra` | `ejecutar_operacion()` | FALLÓ | `Failed`: DID NOT RAISE RuntimeError |
| CP-131 | `test_si_el_oyente_falla_la_operacion_no_se_afecta` | `ejecutar_operacion()` | FALLÓ | `AssertionError`: assert None == 'ok' |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_categoria]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_marca]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_modelo]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_tamano]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_categoria]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_marca]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_modelo]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_tamano]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_categoria]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_marca]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_modelo]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_tamano]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_categoria]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_marca]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_modelo]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_tamano]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is True |
| CP-133 | `test_sin_permiso[permiso_inexistente]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is False |
| CP-133 | `test_sin_permiso[rol_sin_el_permiso]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is False |
| CP-133 | `test_sin_permiso[sin_sesion]` | `tiene_permiso()` | FALLÓ | `AssertionError`: assert None is False |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[alta]` | `crear_clasificacion` | FALLÓ | `assert 200 == 302` |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[confirmar_baja]` | `confirmar_baja_clasificacion` | FALLÓ | `assert 200 == 302` |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[lista]` | `gestionar_clasificaciones` | FALLÓ | `assert 200 == 302` |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[solicitar_baja]` | `solicitar_baja_clasificacion` | FALLÓ | `assert 200 == 302` |
| CP-135 | `test_la_lista_se_ve_sin_permisos[categoria]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-135 | `test_la_lista_se_ve_sin_permisos[marca]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-135 | `test_la_lista_se_ve_sin_permisos[modelo]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-135 | `test_la_lista_se_ve_sin_permisos[tamano]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-categoria]` | `crear_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-marca]` | `crear_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-modelo]` | `crear_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-tamano]` | `crear_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-categoria]` | `confirmar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-marca]` | `confirmar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-modelo]` | `confirmar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-tamano]` | `confirmar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-categoria]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-marca]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-modelo]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-tamano]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-137 | `test_presenta_las_clasificaciones_activas[categoria]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-137 | `test_presenta_las_clasificaciones_activas[marca]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-137 | `test_presenta_las_clasificaciones_activas[modelo]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-137 | `test_presenta_las_clasificaciones_activas[tamano]` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-138 | `test_la_categoria_padre_se_elige_entre_las_activas` | `gestionar_clasificaciones` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-139 | `test_alta_valida[categoria]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `DoesNotExist`: Categoria matching query does not exist. |
| CP-139 | `test_alta_valida[marca]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `DoesNotExist`: Marca matching query does not exist. |
| CP-139 | `test_alta_valida[modelo]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `DoesNotExist`: Modelo matching query does not exist. |
| CP-139 | `test_alta_valida[tamano]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `DoesNotExist`: Tamano matching query does not exist. |
| CP-140 | `test_nombre_invalido[   -categoria]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[   -marca]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[   -modelo]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[   -tamano]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[-categoria]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[-marca]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[-modelo]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[-tamano]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[PINTURAS-categoria]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[PINTURAS-marca]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[PINTURAS-modelo]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[PINTURAS-tamano]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-categoria]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-marca]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-modelo]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-tamano]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-141 | `test_alta_de_una_subcategoria` | `crear_clasificacion` | FALLÓ | `DoesNotExist`: Categoria matching query does not exist. |
| CP-142 | `test_subcategoria_invalida[hermana_repetida-nombre]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-142 | `test_subcategoria_invalida[igual_al_padre-nombre]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-142 | `test_subcategoria_invalida[padre_dado_de_baja-padre]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-142 | `test_subcategoria_invalida[padre_inexistente-padre]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-142 | `test_subcategoria_invalida[tercer_nivel-padre]` | `crear_clasificacion` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-143 | `test_falla_inesperada_en_el_alta[categoria]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-143 | `test_falla_inesperada_en_el_alta[marca]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-143 | `test_falla_inesperada_en_el_alta[modelo]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-143 | `test_falla_inesperada_en_el_alta[tamano]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-144 | `test_solicitar_baja_pide_confirmacion[categoria]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'sin uso' in '' |
| CP-144 | `test_solicitar_baja_pide_confirmacion[marca]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'sin uso' in '' |
| CP-144 | `test_solicitar_baja_pide_confirmacion[modelo]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'sin uso' in '' |
| CP-144 | `test_solicitar_baja_pide_confirmacion[tamano]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'sin uso' in '' |
| CP-145 | `test_solicitar_baja_con_productos_activos[categoria]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert ('tor001' in '') |
| CP-145 | `test_solicitar_baja_con_productos_activos[marca]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert ('tor001' in '') |
| CP-145 | `test_solicitar_baja_con_productos_activos[modelo]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert ('tor001' in '') |
| CP-145 | `test_solicitar_baja_con_productos_activos[tamano]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert ('tor001' in '') |
| CP-146 | `test_solicitar_baja_de_una_categoria_con_subcategorias` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert ('manuales' in '') |
| CP-147 | `test_confirmar_baja[categoria]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert False is True` |
| CP-147 | `test_confirmar_baja[marca]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert False is True` |
| CP-147 | `test_confirmar_baja[modelo]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert False is True` |
| CP-147 | `test_confirmar_baja[tamano]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert False is True` |
| CP-148 | `test_confirmar_baja_cuando_se_asigno_un_producto` | `confirmar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'tor001' in '' |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[confirmar_baja-dada_de_baja]` | `confirmar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no existe' in '' |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[confirmar_baja-inexistente]` | `confirmar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no existe' in '' |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[solicitar_baja-dada_de_baja]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no existe' in '' |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[solicitar_baja-inexistente]` | `solicitar_baja_clasificacion` | FALLÓ | `AssertionError`: assert 'no existe' in '' |
| CP-150 | `test_falla_inesperada_en_la_baja[categoria]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-150 | `test_falla_inesperada_en_la_baja[marca]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-150 | `test_falla_inesperada_en_la_baja[modelo]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-150 | `test_falla_inesperada_en_la_baja[tamano]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `assert 'no se pudo' in ''` |
| CP-151 | `test_si_falla_la_notificacion_la_operacion_se_mantiene[alta]` | `crear_clasificacion`, `ejecutar_operacion()` | FALLÓ | `AssertionError`: assert set() == {'Stanley'} |
| CP-151 | `test_si_falla_la_notificacion_la_operacion_se_mantiene[baja]` | `confirmar_baja_clasificacion`, `ejecutar_operacion()` | FALLÓ | `AssertionError`: assert {'Bahco'} == set() |

---

## 4. Resultado por pieza

| Pieza | Operación | Qué cubre | CP que la ejercitan | Casos que fallan | Error de ejemplo |
|---|---|---|---|---|---|
| P1 | `ejecutar_operacion()` (`apps/comun/operaciones.py`) | Anuncio de operaciones (RNF-10, D-79) | CP-128, CP-129, CP-130, CP-131, CP-139, CP-143, CP-147, CP-150, CP-151 | 22 de 22 | CP-128: `AssertionError`: assert None == 'marca Bosch' |
| P2 | `tiene_permiso()` (`apps/usuarios/servicios.py`) | Permisos (DEP-08, D-80) | CP-132, CP-133 | 19 de 19 | CP-132: `AssertionError`: assert None is True |
| P3 | `gestionar_clasificaciones` (`views/clasificaciones.py`) | Presentar la lista (CO-09, CO-13, CO-17, CO-21) | CP-134, CP-135, CP-137, CP-138 | 10 de 10 | CP-134: `assert 200 == 302` |
| P4 | `crear_clasificacion` (`views/clasificaciones.py`) | Alta (CO-10, CO-14, CO-18, CO-22) | CP-134, CP-136, CP-139, CP-140, CP-141, CP-142, CP-143, CP-151 | 36 de 36 | CP-134: `assert 200 == 302` |
| P5 | `solicitar_baja_clasificacion` (`views/clasificaciones.py`) | Solicitar la baja (CO-11, CO-15, CO-19, CO-23) | CP-134, CP-136, CP-144, CP-145, CP-146, CP-149 | 16 de 16 | CP-134: `assert 200 == 302` |
| P6 | `confirmar_baja_clasificacion` (`views/clasificaciones.py`) | Confirmar la baja (CO-12, CO-16, CO-20, CO-24) | CP-134, CP-136, CP-147, CP-148, CP-149, CP-150, CP-151 | 17 de 17 | CP-134: `assert 200 == 302` |

---

## 5. Análisis

### 5.1 Todos los casos fallan por su regla

| Error | CP | Por qué corresponde a su regla |
|---|---|---|
| `assert None == …`, `DID NOT RAISE` | CP-128 a CP-131 | `ejecutar_operacion()` vacía: no devuelve el resultado, no deja pasar los errores y no anuncia nada. |
| `assert None is True` / `is False` | CP-132, CP-133 | `tiene_permiso()` vacía: no responde si el usuario tiene el permiso. |
| `assert 200 == 302` | CP-134 | Las pantallas no exigen la sesión iniciada: responden en lugar de pedir el inicio de sesión. |
| `TypeError: 'NoneType' object is not subscriptable` | CP-135, CP-137, CP-138, CP-140, CP-142 | La pantalla vacía no entrega la lista de clasificaciones (`items`) ni el formulario (`form`): no hay lista que mostrar, ni categoría padre que elegir, ni error en el campo del dato inválido. Es el equivalente, en una pantalla, de una operación que devuelve `None`. |
| `'no tiene acceso' in ''` | CP-136 | No se controla el permiso: no aparece el mensaje. |
| `DoesNotExist` | CP-139, CP-141 | El alta no registra la clasificación. |
| `'no se pudo' in ''` | CP-143, CP-150 | No se informa la falla inesperada. |
| `'sin uso' / 'tor001' / 'manuales' in ''` | CP-144 a CP-146, CP-148 | La solicitud de baja no muestra la confirmación ni lo que impide la baja. |
| `assert False is True` | CP-147 | La confirmación no da de baja la clasificación. |
| `'no existe' in ''` | CP-149 | No se informa que la clasificación no existe. |
| `assert set() == {'Stanley'}`, `assert {'Bahco'} == set()` | CP-151 | Ni el alta ni la baja se realizan. |

### 5.2 Comparación con la ejecución contra el código anterior

Antes de esta verificación, las pruebas se corrieron en el proyecto con las piezas nuevas vacías pero **con la implementación anterior de la lista y del alta**. Resultado: 82 casos fallaron por su regla y **20 pasaron**:

| Casos que pasaron | Por qué |
|---|---|
| CP-134 (lista y alta) | Las vistas anteriores ya exigían la sesión iniciada. |
| CP-140 (16 casos) y CP-142 (igual a la principal, hermana repetida) | El formulario anterior ya rechazaba esos nombres, pero por una regla distinta: rechazaba cualquier nombre repetido, también entre las dadas de baja y sin tener en cuenta la jerarquía (contradice D-16, CP-27 y CP-29). |

Con la implementación anterior vaciada (esta ejecución), **esos 20 casos fallan por su regla**. Esa ejecución también mostró problemas reales de la implementación anterior, que la implementación del paso 1 tiene que corregir:
- la lista mostraba las clasificaciones dadas de baja (CP-137);
- la subcategoría se registraba sin su categoría padre (CP-141);
- una falla de la base llegaba sin control al usuario (CP-143);
- la baja borraba el registro de forma física, sin confirmación.

### 5.3 Corrección de una prueba durante la fase roja

En la primera ejecución, los 4 casos de CP-134 fallaron con `RuntimeError: Database access not allowed`, **no por su regla**: la prueba crea la marca "Bahco" en la base, pero no pedía acceso a la base de pruebas. Con la aprobación del autor se agregó `db` a los parámetros de la prueba; lo que verifica no cambió.

---

## 6. Conclusión

- **Los 102 casos nuevos fallan por su regla** en el estado inicial del paso 1, con el error que corresponde a lo que verifican.
- Ninguno pasa sin la funcionalidad: no hay casos de "no ocurre" que necesiten otra evidencia en esta fase.
- Después de implementar, la verificación por mutación de los casos nuevos (romper cada regla con el resto implementado) completará la evidencia caso por caso.

**Próximo paso:** implementar el paso 1 (con la aprobación del autor) y registrar la ejecución en `Pruebas_FVerde_Inventario_19.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja3/preparar.py` (vaciado de las vistas anteriores en la copia), `roja3/inicial.xml` (resultado) y `roja3/generar_reporte.py`.
