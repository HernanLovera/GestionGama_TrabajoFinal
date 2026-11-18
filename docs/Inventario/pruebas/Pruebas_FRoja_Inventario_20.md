# Pruebas — Fase roja 20 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 2, lista del inventario (RF-05, CU-15 a CU-22) |
| **Pruebas** | `apps/inventario/tests/test_vistas_inventario.py` y CP-153 en `apps/usuarios/tests/test_servicios.py`: los 40 casos nuevos (CP-152 a CP-173) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_20.md](Pruebas_FVerde_Inventario_20.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas y su documento. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas**.

> **Por qué se hizo sobre una copia.** La pantalla del inventario ya tenía una implementación anterior. Para ver cada prueba fallar como al empezar con TDD, esa implementación se vació, igual que en la fase roja 19. Como la vista se reemplaza en la implementación, se vació en una copia del proyecto y no en el proyecto.

---

## 1. Objetivo y método

**Qué es la fase roja.** En TDD, cada prueba se ejecuta antes de escribir el código y debe fallar porque la funcionalidad todavía no existe, con el error que corresponde a lo que verifica.

**Estado inicial del paso 2.** Lo que ejercitan las pruebas nuevas, sin implementar:

| Pieza | Qué es | Archivo | Estado |
|---|---|---|---|
| P1 | Vista `inventario` | `views/inventario.py` | Lista, filtros, búsqueda, paginación, opciones de los filtros y control de acceso. **Implementación anterior vaciada en la copia** (incluido su control de sesión): devuelve una respuesta vacía, así que tampoco hay página con menú lateral. |
| P2 | Permiso `inventario.ver_inventario` | `apps/usuarios/servicios.py` | Todavía no existe en los permisos provisorios: nadie lo tiene. |

Se mantienen la URL y los modelos (con sus datos de prueba), que no son parte de este paso. Las consultas no usan el anuncio de operaciones.

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja20`): `pytest apps/inventario/tests/test_vistas_inventario.py apps/usuarios/tests/test_servicios.py --no-migrations --create-db`.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **40** (22 CP) |
| Fallaron | **37** (todos por su regla, sección 5.1) |
| Pasaron | **3**: verifican que algo **no** ocurra (sección 5.2) |

---

## 3. Resultado por caso de prueba

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-152 | `test_sin_sesion_se_pide_iniciar_sesion` | Vista `inventario` | FALLÓ | `assert 200 == 302` |
| CP-153 | `test_permiso_de_ver_el_inventario[cajero-False]` | Permiso `inventario.ver_inventario` | PASÓ | — |
| CP-153 | `test_permiso_de_ver_el_inventario[empleado-True]` | Permiso `inventario.ver_inventario` | FALLÓ | `AssertionError`: assert False is True |
| CP-153 | `test_permiso_de_ver_el_inventario[gerente-True]` | Permiso `inventario.ver_inventario` | FALLÓ | `AssertionError`: assert False is True |
| CP-154 | `test_sin_el_permiso_de_ver_el_inventario` | Vista `inventario`, Permiso `inventario.ver_inventario` | FALLÓ | `AssertionError`: assert 'no tiene acceso' in '' |
| CP-155 | `test_boton_del_menu_segun_el_permiso[False]` | Vista `inventario`, Permiso `inventario.ver_inventario` | PASÓ | — |
| CP-155 | `test_boton_del_menu_segun_el_permiso[True]` | Vista `inventario`, Permiso `inventario.ver_inventario` | FALLÓ | `assert ('data-etiqueta="inventario"' in '') is True` |
| CP-156 | `test_muestra_todos_los_productos_activos` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-157 | `test_datos_de_cada_producto` | Vista `inventario` | FALLÓ | `AssertionError`: assert 'mar001' in '' |
| CP-158 | `test_paginacion_y_total` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-159 | `test_filtrar_por_tipo[Empaquetado-esperados0]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-159 | `test_filtrar_por_tipo[Fraccionado-esperados1]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-159 | `test_filtrar_por_tipo[None-esperados2]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-160 | `test_filtrar_por_categoria_incluye_sus_subcategorias[herramientas-esperados0]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-160 | `test_filtrar_por_categoria_incluye_sus_subcategorias[pinturas-esperados1]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-161 | `test_filtrar_por_subcategoria[None-esperados0]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-161 | `test_filtrar_por_subcategoria[martillos-esperados1]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-162 | `test_opciones_de_subcategoria_en_cascada` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-163 | `test_filtrar_por_modelo` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-164 | `test_filtrar_por_tamano` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-165 | `test_filtrar_por_marca` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-166 | `test_filtrar_por_estado_de_stock[Sin stock-esperados0]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-166 | `test_filtrar_por_estado_de_stock[Stock bajo-esperados1]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-166 | `test_filtrar_por_estado_de_stock[Stock ideal-esperados2]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-167 | `test_buscar_por_nombre[-esperados2]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-167 | `test_buscar_por_nombre[TORNI-esperados0]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-167 | `test_buscar_por_nombre[martillo-esperados1]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-167 | `test_buscar_por_nombre[xyz-esperados3]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-168 | `test_buscar_por_codigo[-esperados2]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-168 | `test_buscar_por_codigo[R00-esperados1]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-168 | `test_buscar_por_codigo[Tornillo-esperados3]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-168 | `test_buscar_por_codigo[tor001-esperados0]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-169 | `test_los_filtros_se_combinan[filtros0-esperados0]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-169 | `test_los_filtros_se_combinan[filtros1-esperados1]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-169 | `test_los_filtros_se_combinan[filtros2-esperados2]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-169 | `test_los_filtros_se_combinan[filtros3-esperados3]` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-170 | `test_total_de_resultados_con_filtros` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-171 | `test_opciones_de_los_filtros_solo_activas` | Vista `inventario` | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-172 | `test_al_filtrar_se_actualizan_las_opciones_de_subcategoria` | Vista `inventario` | FALLÓ | `AssertionError`: assert 'neumáticas' in '' |
| CP-173 | `test_las_consultas_no_se_anuncian` | Vista `inventario` | PASÓ | — |

---

## 4. Resultado por pieza

| Pieza | Qué es | Estado inicial | CP que la ejercitan | Casos que fallan |
|---|---|---|---|---|
| P1 | Vista `inventario` (`views/inventario.py`) | Lista, filtros, búsqueda, paginación, opciones de los filtros y control de acceso. **Implementación anterior vaciada en la copia** (incluido su control de sesión): devuelve una respuesta vacía, así que tampoco hay página con menú lateral. | CP-152, CP-154, CP-155, CP-156, CP-157, CP-158, CP-159, CP-160, CP-161, CP-162, CP-163, CP-164, CP-165, CP-166, CP-167, CP-168, CP-169, CP-170, CP-171, CP-172, CP-173 | 35 de 37 |
| P2 | Permiso `inventario.ver_inventario` (`apps/usuarios/servicios.py`) | Todavía no existe en los permisos provisorios: nadie lo tiene. | CP-153, CP-154, CP-155 | 4 de 6 |

---

## 5. Análisis

### 5.1 Los casos que fallan, fallan por su regla

| Error | CP | Por qué corresponde a su regla |
|---|---|---|
| `assert 200 == 302` | CP-152 | La pantalla no exige la sesión iniciada. |
| `assert False is True` | CP-153 (gerente y empleado) | El permiso de ver el inventario todavía no existe. |
| `'no tiene acceso' in ''` | CP-154 | La pantalla no controla el permiso ni informa la falta de acceso. |
| `'data-etiqueta="inventario"' in ''` | CP-155 (con permiso) | No hay página con el menú lateral (ni el permiso). |
| `TypeError: 'NoneType' object is not subscriptable` | CP-156, CP-158 a CP-171 | La pantalla vacía no entrega la lista de productos, el total ni las opciones de los filtros: no hay nada que listar, filtrar ni contar. Es el equivalente, en una pantalla, de una operación que devuelve `None`. |
| `'mar001' in ''` | CP-157 | La lista no muestra los datos de los productos. |
| `'neumáticas' in ''` | CP-172 | Al filtrar no se devuelven los desplegables de subcategoría. |

### 5.2 Casos que pasan sin la funcionalidad

| Caso | Por qué pasa | Evidencia pendiente |
|---|---|---|
| CP-153 (rol "cajero") | Verifica que un rol sin el permiso **no** lo tenga; sin el permiso, nadie lo tiene. | Mutación: dar el permiso a cualquier rol. |
| CP-155 (sin permiso) | Verifica que el botón **no** aparezca; sin página, tampoco aparece. | Mutación: mostrar el botón sin consultar el permiso. |
| CP-173 | Verifica que las consultas **no** se anuncien; sin pantalla, nada se anuncia. | Mutación: anunciar las consultas. |

Como con los casos de este tipo en el modelo (fase roja 18), su evidencia de que detectan su regla será la verificación por mutación, después de implementar.

### 5.3 Ejecución contra el código anterior

Antes del estado inicial, las pruebas se corrieron en el proyecto contra la implementación anterior de la pantalla. Resultado: pasaron 2 de los 40 casos nuevos, y los demás fallaron así: 36 con `FieldError`, 2 con `AssertionError`.

- La vista anterior **no funciona con el modelo actual**: filtra por el campo `activo`, que ya no existe (el modelo usa `baja`). Por eso casi todos los casos fallaban con el mismo `FieldError`, que no corresponde a su regla, y hacía falta el estado inicial.
- Además, usaba los valores viejos de los parámetros (`empaquetado`, nombres en lugar de ids, etc.), que se actualizan en este paso.

### 5.4 Corrección de una prueba durante la fase roja

En la primera ejecución, 33 casos fallaron **en la preparación** con `TypeError: crear() got multiple values for keyword argument 'es_fraccionable'`: la función auxiliar de la *fixture* `catalogo` pasaba siempre `es_fraccionable=False`, y para el tornillo se agregaba además `es_fraccionable=True`. Con la aprobación del autor, `es_fraccionable` pasó a ser un parámetro de esa función (por defecto, falso); lo que verifican las pruebas no cambió.

---

## 6. Conclusión

- **37 de los 40 casos nuevos fallan por su regla** en el estado inicial del paso 2.
- **Los 3 restantes verifican que algo no ocurra**; su evidencia será la verificación por mutación.

**Próximo paso:** implementar el paso 2 (con la aprobación del autor) y registrar la ejecución en `Pruebas_FVerde_Inventario_21.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja20/actual.xml` (contra el código anterior), `roja20/inicial.xml` (estado inicial) y `roja20/generar_reporte.py`.
