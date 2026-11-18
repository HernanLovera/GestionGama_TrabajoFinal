# Pruebas: verificación por mutación, Inventario, ejecución 3

| | |
|---|---|
| **Fecha** | 16/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 1, clasificaciones, con el anuncio de operaciones y los permisos |
| **Pruebas** | Los 102 casos nuevos (CP-128 a CP-151) que pasan en la [fase verde 19](Pruebas_FVerde_Inventario_19.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Fase roja** | [Pruebas_FRoja_Inventario_19.md](Pruebas_FRoja_Inventario_19.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_2.md](Pruebas_Mutacion_Inventario_2.md) (modelo) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

**Por qué se hace.** La fase roja mostró que los casos fallan cuando la funcionalidad no existe. Esta verificación, hecha con la implementación ya aplicada, comprueba algo más fino: que cada caso falla cuando se rompe **la regla puntual** que dice verificar, con el resto de la implementación funcionando.

**Método** (el mismo de las verificaciones anteriores):
1. Se copió el proyecto ya implementado al área temporal, con su propia base de prueba (`test_gamagestion_mutacion3`). Línea base: **102 casos pasan**.
2. Cada **mutación** rompe una sola regla de la implementación del paso 1: en `ejecutar_operacion`, en `tiene_permiso`, en las vistas, en el formulario de categorías o en las plantillas.
3. Para cada mutación se corrieron las pruebas del paso 1 y se registró qué casos pasaron a fallar y con qué error. Después se restauró la copia.
4. Para cada caso se buscó al menos una mutación **de su propia regla** que lo haga fallar.

Al cruzar los resultados del primer catálogo (C01 a C38) quedaron 29 casos sin una mutación de su regla, porque el catálogo no rompía esas reglas: los errores que detecta el propio formulario (nombre vacío o largo, padre inexistente o de tercer nivel), la ventana de confirmación y los permisos del gerente y de quien no tiene rol o sesión. Se agregaron las mutaciones C39 a C43.

**Comando por mutación** (en la copia): `pytest apps/comun apps/usuarios/tests/test_servicios.py apps/inventario/tests/test_vistas_clasificaciones.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Mutaciones ejecutadas | **43** |
| Detectadas por al menos una prueba | **41** |
| No detectadas | **2**: C22 y C33, equivalentes (sección 5) |
| Casos verificados | **102** (24 CP) |
| Casos que fallan con una mutación de su propia regla | **102** |

---

## 3. Resultado por caso de prueba

| CP | Caso | Mutaciones de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-128 | `test_exito_devuelve_el_resultado_y_lo_anuncia` | C01, C07 | C07: `AssertionError`: assert None == 'marca Bosch' | 0 |
| CP-129 | `test_datos_invalidos_no_se_anuncian` | C02 | C02: `AssertionError`: assert [{'usuario': ...: False, ...}] == [] | 0 |
| CP-130 | `test_falla_inesperada_se_anuncia_y_se_registra` | C03, C05, C06 | C05: `AssertionError`: assert 'Alta de marca' in '' | 0 |
| CP-131 | `test_si_el_oyente_falla_la_operacion_no_se_afecta` | C04, C07 | C07: `AssertionError`: assert None == 'ok' | 1 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_categoria]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_marca]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_modelo]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_tamano]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_categoria]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_marca]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_modelo]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_tamano]` | C08 | C08: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_categoria]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_marca]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_modelo]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_tamano]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_categoria]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_marca]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_modelo]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-132 | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_tamano]` | C41 | C41: `AssertionError`: assert False is True | 0 |
| CP-133 | `test_sin_permiso[permiso_inexistente]` | C09 | C09: `AssertionError`: assert True is False | 0 |
| CP-133 | `test_sin_permiso[rol_sin_el_permiso]` | C42 | C42: `AssertionError`: assert True is False | 0 |
| CP-133 | `test_sin_permiso[sin_sesion]` | C43 | C43: `AssertionError`: assert True is False | 0 |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[alta]` | C15 | C15: `assert 200 == 302` | 0 |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[confirmar_baja]` | C29 | C29: `assert 200 == 302` | 0 |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[lista]` | C11 | C11: `assert 200 == 302` | 0 |
| CP-134 | `test_sin_sesion_se_pide_iniciar_sesion[solicitar_baja]` | C23 | C23: `assert 200 == 302` | 0 |
| CP-135 | `test_la_lista_se_ve_sin_permisos[categoria]` | C14 | C14: `assert '/inventario/clasificaciones/categoria/1/baja/' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja…` | 0 |
| CP-135 | `test_la_lista_se_ve_sin_permisos[marca]` | C14 | C14: `assert '/inventario/clasificaciones/marca/5/baja/' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja mod…` | 0 |
| CP-135 | `test_la_lista_se_ve_sin_permisos[modelo]` | C14 | C14: `assert '/inventario/clasificaciones/modelo/1/baja/' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja mo…` | 0 |
| CP-135 | `test_la_lista_se_ve_sin_permisos[tamano]` | C14 | C14: `assert '/inventario/clasificaciones/tamano/1/baja/' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja mo…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-categoria]` | C16, C17, C35 | C16: `assert 'no tiene acceso' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>categoría nueva registrada con éxito.</p…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-marca]` | C16, C17, C35 | C16: `assert 'no tiene acceso' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>marca nueva registrada con éxito.</p>\n<…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-modelo]` | C16, C17, C35 | C16: `assert 'no tiene acceso' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>modelo nueva registrado con éxito.</p>\n…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[alta-tamano]` | C16, C17, C35 | C16: `assert 'no tiene acceso' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>tamaño nueva registrado con éxito.</p>\n…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-categoria]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialo…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-marca]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialo…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-modelo]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialo…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[confirmar_baja-tamano]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialo…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-categoria]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdial…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-marca]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdial…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-modelo]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdial…` | 0 |
| CP-136 | `test_sin_el_permiso_de_la_operacion[solicitar_baja-tamano]` | C24, C35 | C24: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdial…` | 0 |
| CP-137 | `test_presenta_las_clasificaciones_activas[categoria]` | C10 | C10: `assert False` | 1 |
| CP-137 | `test_presenta_las_clasificaciones_activas[marca]` | C10 | C10: `assert False` | 0 |
| CP-137 | `test_presenta_las_clasificaciones_activas[modelo]` | C10 | C10: `assert False` | 0 |
| CP-137 | `test_presenta_las_clasificaciones_activas[tamano]` | C10 | C10: `assert False` | 0 |
| CP-138 | `test_la_categoria_padre_se_elige_entre_las_activas` | C12, C13 | C12: `assert {<Categoria: ...ia: Pinturas>} == {<Categoria: ...ia: Manuales>}` | 1 |
| CP-139 | `test_alta_valida[categoria]` | C01, C21, C34 | C21: `assert 'éxito' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>categoría nueva registrada.</p>\n</div>\n\n...011 …` | 1 |
| CP-139 | `test_alta_valida[marca]` | C01, C21, C34 | C21: `assert 'éxito' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>marca nueva registrada.</p>\n</div>\n\n\n\n...011 …` | 0 |
| CP-139 | `test_alta_valida[modelo]` | C01, C21, C34 | C21: `assert 'éxito' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>modelo nueva registrado.</p>\n</div>\n\n\n\...011 …` | 0 |
| CP-139 | `test_alta_valida[tamano]` | C01, C21, C34 | C21: `assert 'éxito' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>tamaño nueva registrado.</p>\n</div>\n\n\n\...011 …` | 0 |
| CP-140 | `test_nombre_invalido[   -categoria]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[   -marca]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[   -modelo]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[   -tamano]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[-categoria]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[-marca]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[-modelo]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[-tamano]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[PINTURAS-categoria]` | C02, C18, C39 | C18: `assert 'nombre' in set()` | 1 |
| CP-140 | `test_nombre_invalido[PINTURAS-marca]` | C02, C18, C39 | C18: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[PINTURAS-modelo]` | C02, C18, C39 | C18: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[PINTURAS-tamano]` | C02, C18, C39 | C18: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-categoria]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-marca]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-modelo]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-140 | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-tamano]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-141 | `test_alta_de_una_subcategoria` | C19 | C19: `assert None == <Categoria: Herramientas>` | 3 |
| CP-142 | `test_subcategoria_invalida[hermana_repetida-nombre]` | C02, C18, C39 | C18: `assert 'nombre' in set()` | 1 |
| CP-142 | `test_subcategoria_invalida[igual_al_padre-nombre]` | C39 | C39: `assert 'nombre' in set()` | 0 |
| CP-142 | `test_subcategoria_invalida[padre_dado_de_baja-padre]` | C12, C39 | C12: `AssertionError`: assert 'éxito' not in '\n\n\n<div ... \n</ul>\n' | 0 |
| CP-142 | `test_subcategoria_invalida[padre_inexistente-padre]` | C39 | C39: `assert 'padre' in set()` | 0 |
| CP-142 | `test_subcategoria_invalida[tercer_nivel-padre]` | C39 | C39: `assert 'padre' in set()` | 0 |
| CP-143 | `test_falla_inesperada_en_el_alta[categoria]` | C03, C06, C20, C35 | C20: `assert 'no se pudo' in '\n\n\n\n\n\n\n<form class="clasificacion-alta"\n hx-post="/inventario/clasificaciones/categoria/crear/"\n h...011 1v…` | 1 |
| CP-143 | `test_falla_inesperada_en_el_alta[marca]` | C03, C06, C20, C35 | C20: `assert 'no se pudo' in '\n\n\n\n\n\n\n<form class="clasificacion-alta"\n hx-post="/inventario/clasificaciones/marca/crear/"\n hx-ta...011 1v…` | 0 |
| CP-143 | `test_falla_inesperada_en_el_alta[modelo]` | C03, C06, C20, C35 | C20: `assert 'no se pudo' in '\n\n\n\n\n\n\n<form class="clasificacion-alta"\n hx-post="/inventario/clasificaciones/modelo/crear/"\n hx-t...011 1v…` | 0 |
| CP-143 | `test_falla_inesperada_en_el_alta[tamano]` | C03, C06, C20, C35 | C20: `assert 'no se pudo' in '\n\n\n\n\n\n\n<form class="clasificacion-alta"\n hx-post="/inventario/clasificaciones/tamano/crear/"\n hx-t...011 1v…` | 0 |
| CP-144 | `test_solicitar_baja_pide_confirmacion[categoria]` | C40 | C40: `assert '/inventario/clasificaciones/categoria/39/baja/confirmar/' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal…` | 0 |
| CP-144 | `test_solicitar_baja_pide_confirmacion[marca]` | C40 | C40: `assert '/inventario/clasificaciones/marca/18/baja/confirmar/' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caj…` | 0 |
| CP-144 | `test_solicitar_baja_pide_confirmacion[modelo]` | C40 | C40: `assert '/inventario/clasificaciones/modelo/14/baja/confirmar/' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-ca…` | 0 |
| CP-144 | `test_solicitar_baja_pide_confirmacion[tamano]` | C40 | C40: `assert '/inventario/clasificaciones/tamano/14/baja/confirmar/' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-ca…` | 0 |
| CP-145 | `test_solicitar_baja_con_productos_activos[categoria]` | C25, C36, C38 | C25: `assert ('tor001' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...ar…` | 0 |
| CP-145 | `test_solicitar_baja_con_productos_activos[marca]` | C25, C36, C38 | C25: `assert ('tor001' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...ar…` | 0 |
| CP-145 | `test_solicitar_baja_con_productos_activos[modelo]` | C25, C36, C38 | C25: `assert ('tor001' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...ar…` | 0 |
| CP-145 | `test_solicitar_baja_con_productos_activos[tamano]` | C25, C36, C38 | C25: `assert ('tor001' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...ar…` | 0 |
| CP-146 | `test_solicitar_baja_de_una_categoria_con_subcategorias` | C26, C37 | C26: `assert ('manuales' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...…` | 0 |
| CP-147 | `test_confirmar_baja[categoria]` | C01, C10, C30, C34 | C01: `AssertionError`: assert [] == [{'usuario': ...': True, ...}] | 0 |
| CP-147 | `test_confirmar_baja[marca]` | C01, C10, C30, C34 | C01: `AssertionError`: assert [] == [{'usuario': ...': True, ...}] | 0 |
| CP-147 | `test_confirmar_baja[modelo]` | C01, C10, C30, C34 | C01: `AssertionError`: assert [] == [{'usuario': ...': True, ...}] | 0 |
| CP-147 | `test_confirmar_baja[tamano]` | C01, C10, C30, C34 | C01: `AssertionError`: assert [] == [{'usuario': ...': True, ...}] | 0 |
| CP-148 | `test_confirmar_baja_cuando_se_asigno_un_producto` | C31, C36, C38 | C31: `assert 'tor001' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ... </…` | 2 |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[confirmar_baja-dada_de_baja]` | C27, C28, C35 | C27: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` | 1 |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[confirmar_baja-inexistente]` | C28, C35 | C28: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` | 0 |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[solicitar_baja-dada_de_baja]` | C27, C28, C35 | C27: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...…` | 1 |
| CP-149 | `test_clasificacion_inexistente_o_dada_de_baja[solicitar_baja-inexistente]` | C28, C35 | C28: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` | 0 |
| CP-150 | `test_falla_inesperada_en_la_baja[categoria]` | C03, C06, C32, C35 | C32: `assert 'no se pudo' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ..…` | 1 |
| CP-150 | `test_falla_inesperada_en_la_baja[marca]` | C03, C06, C32, C35 | C32: `assert 'no se pudo' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ..…` | 1 |
| CP-150 | `test_falla_inesperada_en_la_baja[modelo]` | C03, C06, C32, C35 | C32: `assert 'no se pudo' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ..…` | 1 |
| CP-150 | `test_falla_inesperada_en_la_baja[tamano]` | C03, C06, C32, C35 | C32: `assert 'no se pudo' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ..…` | 1 |
| CP-151 | `test_si_falla_la_notificacion_la_operacion_se_mantiene[alta]` | C04, C21, C34 | C04: `assert 'éxito' in '\n\n\n\n\n<div class="modal-error clasificacion-error" role="alert">\n <p>no se pudo dar de alta la marca. intente...011 …` | 0 |
| CP-151 | `test_si_falla_la_notificacion_la_operacion_se_mantiene[baja]` | C04, C30, C34 | C04: `assert 'éxito' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...s re…` | 0 |

---

## 4. Resultado por mutación

| Mutación | Regla alterada | Archivo | CP que deberían detectarla | CP que la detectaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|---|
| C01 | no se anuncia el éxito | `operaciones.py` | CP-128, CP-139, CP-147 | CP-128, CP-139, CP-141, CP-147 (10 casos) | Detectada | CP-128: `AssertionError`: assert [] == [{'usuario': ...': True, ...}] |
| C02 | los datos inválidos también se anuncian como falla | `operaciones.py` | CP-129, CP-140, CP-142 | CP-129, CP-140, CP-142, CP-148 (7 casos) | Detectada | CP-129: `AssertionError`: assert [{'usuario': ...: False, ...}] == [] |
| C03 | no se anuncia la falla inesperada | `operaciones.py` | CP-130, CP-143, CP-150 | CP-130, CP-143, CP-150 (9 casos) | Detectada | CP-130: `AssertionError`: assert [] == [{'usuario': ...: False, ...}] |
| C04 | anuncio con send (la falla de quien escucha interrumpe) | `operaciones.py` | CP-131, CP-151 | CP-131, CP-151 (3 casos) | Detectada | CP-131: `RuntimeError`: falla del módulo de notificaciones |
| C05 | la falla inesperada no se registra en el log | `operaciones.py` | CP-130 | CP-130 (1 caso) | Detectada | CP-130: `AssertionError`: assert 'Alta de marca' in '' |
| C06 | la falla inesperada no llega a quien llamó | `operaciones.py` | CP-130, CP-143, CP-150 | CP-130, CP-131, CP-143, CP-150 (10 casos) | Detectada | CP-130: `Failed`: DID NOT RAISE RuntimeError |
| C07 | no se devuelve el resultado de la operación | `operaciones.py` | CP-128, CP-131 | CP-128, CP-131 (2 casos) | Detectada | CP-128: `AssertionError`: assert None == 'marca Bosch' |
| C08 | el empleado no tiene los permisos de clasificaciones | `servicios.py` | CP-132 | CP-132 (8 casos) | Detectada | CP-132: `AssertionError`: assert False is True |
| C09 | un permiso desconocido da acceso | `servicios.py` | CP-133 | CP-133 (1 caso) | Detectada | CP-133: `AssertionError`: assert True is False |
| C10 | la lista incluye las dadas de baja | `clasificaciones.py` | CP-137, CP-147 | CP-137, CP-138, CP-147, CP-149 (11 casos) | Detectada | CP-137: `assert False` |
| C11 | la lista no exige sesión | `clasificaciones.py` | CP-134 | CP-134 (1 caso) | Detectada | CP-134: `assert 200 == 302` |
| C12 | la categoría padre ofrece las dadas de baja | `forms.py` | CP-138, CP-142 | CP-137, CP-138, CP-142 (3 casos) | Detectada | CP-138: `assert {<Categoria: ...ia: Pinturas>} == {<Categoria: ...ia: Manuales>}` |
| C13 | la categoría padre es obligatoria | `forms.py` | CP-138 | CP-138, CP-139, CP-140, CP-143 (4 casos) | Detectada | CP-138: `assert True is False` |
| C14 | el tacho no se muestra | `_lista_clasificaciones.html` | CP-135 | CP-135 (4 casos) | Detectada | CP-135: `assert '/inventario/clasificaciones/categoria/1/baja/' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja…` |
| C15 | el alta no exige sesión | `clasificaciones.py` | CP-134 | CP-134 (1 caso) | Detectada | CP-134: `assert 200 == 302` |
| C16 | el alta no controla el permiso | `clasificaciones.py` | CP-136 | CP-136 (4 casos) | Detectada | CP-136: `assert 'no tiene acceso' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>categoría nueva registrada con éxito.</p…` |
| C17 | el alta controla el permiso de baja | `clasificaciones.py` | CP-136 | CP-136 (4 casos) | Detectada | CP-136: `AssertionError`: tiene_permiso(<Usuario: (empleado@gama.com)>, 'inventario.alta_categoria') call not found |
| C18 | el error del modelo no se muestra en el formulario | `clasificaciones.py` | CP-140, CP-142 | CP-140, CP-142 (5 casos) | Detectada | CP-140: `assert 'nombre' in set()` |
| C19 | el alta no pasa la categoría padre | `clasificaciones.py` | CP-141 | CP-141, CP-142 (2 casos) | Detectada | CP-141: `assert None == <Categoria: Herramientas>` |
| C20 | la falla del alta no se informa | `clasificaciones.py` | CP-143 | CP-143 (4 casos) | Detectada | CP-143: `assert 'no se pudo' in '\n\n\n\n\n\n\n<form class="clasificacion-alta"\n hx-post="/inventario/clasificaciones/categoria/crear/"\n h...011 1v…` |
| C21 | el éxito del alta no se informa | `clasificaciones.py` | CP-139, CP-151 | CP-139, CP-141, CP-151 (6 casos) | Detectada | CP-139: `assert 'éxito' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>categoría nueva registrada.</p>\n</div>\n\n...011 …` |
| C22 | tras el alta la lista no se actualiza | `clasificaciones.py` | CP-139 | — (0 casos) | **No detectada** | — |
| C23 | solicitar la baja no exige sesión | `clasificaciones.py` | CP-134 | CP-134 (1 caso) | Detectada | CP-134: `assert 200 == 302` |
| C24 | la baja (solicitar y confirmar) no controla el permiso | `clasificaciones.py` | CP-136 | CP-136 (8 casos) | Detectada | CP-136: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialo…` |
| C25 | solicitar la baja no verifica los productos | `clasificaciones.py` | CP-145 | CP-145 (4 casos) | Detectada | CP-145: `assert ('tor001' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...ar…` |
| C26 | solicitar la baja no verifica las subcategorías | `clasificaciones.py` | CP-146 | CP-146 (1 caso) | Detectada | CP-146: `assert ('manuales' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...…` |
| C27 | una dada de baja se trata como existente | `clasificaciones.py` | CP-149 | CP-149 (2 casos) | Detectada | CP-149: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` |
| C28 | lo inexistente no se informa | `clasificaciones.py` | CP-149 | CP-149 (4 casos) | Detectada | CP-149: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` |
| C29 | confirmar la baja no exige sesión | `clasificaciones.py` | CP-134 | CP-134 (1 caso) | Detectada | CP-134: `assert 200 == 302` |
| C30 | confirmar la baja no da de baja | `clasificaciones.py` | CP-147, CP-151 | CP-147, CP-148, CP-150, CP-151 (10 casos) | Detectada | CP-147: `assert False is True` |
| C31 | si se asignó un producto mientras tanto, no se muestra qué lo impide | `clasificaciones.py` | CP-148 | CP-148 (1 caso) | Detectada | CP-148: `assert 'tor001' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ... </…` |
| C32 | la falla de la baja no se informa | `clasificaciones.py` | CP-150 | CP-150 (4 casos) | Detectada | CP-150: `assert 'no se pudo' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ..…` |
| C33 | tras la baja la lista no se actualiza | `clasificaciones.py` | CP-147 | — (0 casos) | **No detectada** | — |
| C34 | la lista no muestra el mensaje de éxito | `_lista_clasificaciones.html` | CP-139, CP-147, CP-151 | CP-139, CP-141, CP-147, CP-151 (11 casos) | Detectada | CP-139: `assert 'éxito' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n</div>\n\n\n\n\n\n<form class="clasificacion-alta"...0…` |
| C35 | la lista no muestra el mensaje de error | `_lista_clasificaciones.html` | CP-136, CP-143, CP-149, CP-150 | CP-136, CP-143, CP-149, CP-150 (24 casos) | Detectada | CP-136: `assert 'no tiene acceso' in '\n\n\n\n\n<div class="modal-error clasificacion-error" role="alert">\n</div>\n\n\n\n<form class="clasificacion-…` |
| C36 | el aviso no lista los productos | `_clasificacion_en_uso.html` | CP-145, CP-148 | CP-145, CP-148 (5 casos) | Detectada | CP-145: `assert ('tor001' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...ac…` |
| C37 | el aviso no lista las subcategorías | `_clasificacion_en_uso.html` | CP-146 | CP-146 (1 caso) | Detectada | CP-146: `assert ('manuales' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` |
| C38 | el modal nunca muestra lo que impide la baja | `_modal_clasificaciones.html` | CP-145, CP-146, CP-148 | CP-145, CP-148 (5 casos) | Detectada (parcial) | CP-145: `assert ('tor001' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ... <…` |
| C39 | el formulario con errores no se devuelve (se muestra uno vacío) | `clasificaciones.py` | CP-140, CP-142 | CP-140, CP-142 (21 casos) | Detectada | CP-140: `assert 'nombre' in set()` |
| C40 | el tacho no muestra la ventana de confirmación | `clasificaciones.py` | CP-144 | CP-144 (4 casos) | Detectada | CP-144: `assert '/inventario/clasificaciones/categoria/39/baja/confirmar/' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal…` |
| C41 | el gerente no tiene los permisos de clasificaciones | `servicios.py` | CP-132 | CP-132 (8 casos) | Detectada | CP-132: `AssertionError`: assert False is True |
| C42 | cualquier rol tiene los permisos | `servicios.py` | CP-133 | CP-133 (1 caso) | Detectada | CP-133: `AssertionError`: assert True is False |
| C43 | quien no inició sesión tiene los permisos | `servicios.py` | CP-133 | CP-133 (1 caso) | Detectada | CP-133: `AssertionError`: assert True is False |

---

## 5. Hallazgos

### 5.1 Todos los casos fallan por su propia regla

Los **102 casos** fallan con al menos una mutación de su propia regla. Algunos ejemplos:

| Caso | Mutación | Qué detecta |
|---|---|---|
| CP-137 | C10: la lista incluye las dadas de baja | El control del atributo `baja` en la lista que muestra la pantalla. |
| CP-141 | C19: el alta no pasa la categoría padre | La subcategoría se registraría como raíz. |
| CP-148 | C31: no se muestra lo que impide la baja | La baja rechazada al confirmar (un producto se asignó mientras tanto). |
| CP-151 | C04: el anuncio usa `send` en lugar de `send_robust` | Una falla del módulo de notificaciones interrumpiría la operación. |
| CP-133 | C43: quien no inició sesión tiene los permisos | El permiso provisorio no se otorga sin rol. |

### 5.2 Mutaciones no detectadas: equivalentes

**C22 y C33: "tras el alta (o la baja) la lista no se actualiza".** Después de registrar el alta o la baja, la vista vuelve a armar el contexto, para que la lista refleje el cambio. Pero la lista de Django (`queryset`) no se consulta al armar el contexto, sino recién al dibujar la página, así que ya incluye el cambio aunque el contexto no se vuelva a armar. La mutación no cambia lo que ve el usuario: es **equivalente**.

**Observación sobre el código, corregida:** como consecuencia, esas dos líneas (`contexto = armar_contexto(tipo)` después del éxito, en el alta y en la baja) no cambiaban el resultado; en el alta tampoco hacía falta para dejar el formulario vacío, porque el contexto inicial ya lo trae vacío. Con la aprobación del autor se quitaron (refactorización), y en su lugar quedó un comentario que explica por qué no hace falta volver a armar el contexto. La suite completa siguió pasando ([fase verde 20](Pruebas_FVerde_Inventario_20.md)).

### 5.3 Mutaciones detectadas de forma parcial

**C38 ("el modal nunca muestra lo que impide la baja"):** la detectan CP-145 y CP-148, pero no CP-146. CP-146 busca el nombre de la subcategoría activa, y la lista de categorías (que se muestra en su lugar) también la incluye. La regla igual está cubierta en CP-146 por C26 (no se verifican las subcategorías) y C37 (el aviso no lista las subcategorías).

---

## 6. Conclusión

- **Los 102 casos nuevos fallan cuando se rompe la regla que verifican.** Junto con la [fase roja 19](Pruebas_FRoja_Inventario_19.md) (fallan cuando la funcionalidad no existe), cada caso tiene las dos evidencias.
- **41 de las 43 mutaciones se detectan.** Las dos que no son equivalentes; mostraron dos líneas del código que no cambiaban el resultado, que se quitaron (sección 5.2).

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion3/catalogo.py` (C01 a C43), `mutacion3/ejecutar.py`, `mutacion3/res_CNN.xml` y `mutacion3/resultados.json`.
