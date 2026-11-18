# Pruebas: verificación por mutación, Inventario, ejecución 5

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 2, la lista del inventario, con el permiso de ver el inventario |
| **Pruebas** | Los 50 casos del paso 2 (CP-152 a CP-176) que pasan en la [fase verde 22](Pruebas_FVerde_Inventario_22.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Fases rojas** | [Pruebas_FRoja_Inventario_20.md](Pruebas_FRoja_Inventario_20.md) y [Pruebas_FRoja_Inventario_21.md](Pruebas_FRoja_Inventario_21.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_4.md](Pruebas_Mutacion_Inventario_4.md) (paso 2, antes de cubrir sus hallazgos) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

**Por qué se repite.** La verificación 4 mostró siete reglas del paso 2 que ninguna prueba detectaba. Con la aprobación del autor se ajustaron CP-157 y CP-171, se agregaron CP-174 a CP-176 y se implementó lo que faltaba de D-101 ([fase roja 21](Pruebas_FRoja_Inventario_21.md) y [fase verde 22](Pruebas_FVerde_Inventario_22.md)). Esta ejecución repite el catálogo para comprobar que ahora sí se detectan.

**Método** (el mismo de la verificación 4):
1. Se copió el proyecto actual al área temporal, con su propia base de prueba (`test_gamagestion_mutacion5`). Línea base: **50 casos pasan**.
2. Cada mutación rompe una sola regla. Se corrieron las pruebas del paso 2 y se registró qué casos pasaron a fallar. Después se restauró la copia.
3. Para cada caso se buscó al menos una mutación **de su propia regla** que lo haga fallar.

**Cambios en el catálogo respecto de la verificación 4:**
- M26 a M28 rompen la misma regla que antes, pero sobre la línea nueva del recorrido de marca, modelo y tamaño.
- M22, M23, M42 y M43 ahora tienen los CP que deberían detectarlas (CP-174, CP-175 y CP-176).
- **M50** (nueva) rompe la regla implementada en la fase verde 22: una marca, un modelo o un tamaño dado de baja se toma como filtro.
- **M51** (nueva): al cruzar los resultados, el caso "subcategoría sin categoría" de CP-174 no tenía una mutación de su regla, así que se agregó: sin categoría elegida, la subcategoría se toma igual.

**Comando por mutación** (en la copia): `pytest apps/usuarios/tests/test_servicios.py apps/inventario/tests/test_vistas_inventario.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Verificación 4 | Verificación 5 |
|---|---|---|
| Mutaciones ejecutadas | 49 | **51** |
| Detectadas por al menos una prueba | 41 | **50** |
| No detectadas | 8 | **1**: M13 (el orden, que se decidió no verificar: D-94) |
| Casos verificados | 40 (22 CP) | **50** (25 CP) |
| Casos que fallan con una mutación de su propia regla | 40 | **50** |

---

## 3. Resultado por caso de prueba

| CP | Caso | Mutaciones de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-152 | `test_sin_sesion_se_pide_iniciar_sesion` | M01 | M01: `VariableDoesNotExist`: Failed lookup for key [email] in <SimpleLazyObject: <django.contrib.auth.models.AnonymousUser object at 0x000002024D60BA10>> | 0 |
| CP-153 | `test_permiso_de_ver_el_inventario[cajero-False]` | M05 | M05: `AssertionError`: assert True is False | 0 |
| CP-153 | `test_permiso_de_ver_el_inventario[empleado-True]` | M03 | M03: `AssertionError`: assert False is True | 0 |
| CP-153 | `test_permiso_de_ver_el_inventario[gerente-True]` | M04 | M04: `AssertionError`: assert False is True | 0 |
| CP-154 | `test_sin_el_permiso_de_ver_el_inventario` | M02, M05, M06 | M02: `assert 'no tiene acceso' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) …` | 0 |
| CP-155 | `test_boton_del_menu_segun_el_permiso[False]` | M05, M07, M09 | M07: `assert ('data-etiqueta="inventario"' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta…` | 0 |
| CP-155 | `test_boton_del_menu_segun_el_permiso[True]` | M08 | M08: `assert ('data-etiqueta="inventario"' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta…` | 1 |
| CP-156 | `test_muestra_todos_los_productos_activos` | M10 | M10: `AssertionError`: assert {'BAJ001', 'M...1', 'TOR001F'} == {'MAN001', 'M...1', 'TOR001F'} | 3 |
| CP-157 | `test_datos_de_cada_producto` | M14, M15, M16, M17 | M14: `assert '2.240,00' in '\n\n\n\n<div class="panel" id="tabla-productos">\n <div class="tabla-envoltorio">\n <table class="tabla">\n... </div>\…` | 1 |
| CP-158 | `test_paginacion_y_total` | M11, M12 | M11: `assert 16 == 15` | 2 |
| CP-159 | `test_filtrar_por_tipo[Empaquetado-esperados0]` | M18 | M18: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAN001', 'M...01', 'TOR001'} | 3 |
| CP-159 | `test_filtrar_por_tipo[Fraccionado-esperados1]` | M18 | M18: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'TOR001F'} | 2 |
| CP-159 | `test_filtrar_por_tipo[None-esperados2]` | M45 | M45: `AssertionError`: assert {'MAN001', 'M...01', 'TOR001'} == {'MAN001', 'M...1', 'TOR001F'} | 3 |
| CP-160 | `test_filtrar_por_categoria_incluye_sus_subcategorias[herramientas-esperados0]` | M19, M20, M46 | M20: `AssertionError`: assert {'MAN001', 'T...1', 'TOR001F'} == {'MAN001', 'M...1', 'TOR001F'} | 4 |
| CP-160 | `test_filtrar_por_categoria_incluye_sus_subcategorias[pinturas-esperados1]` | M46 | M46: `AssertionError`: assert set() == {'PIN001'} | 2 |
| CP-161 | `test_filtrar_por_subcategoria[None-esperados0]` | M19, M21 | M21: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAN001', 'MAR001'} | 3 |
| CP-161 | `test_filtrar_por_subcategoria[martillos-esperados1]` | M21 | M21: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAR001'} | 3 |
| CP-162 | `test_opciones_de_subcategoria_en_cascada` | M24, M25 | M24: `assert {<Categoria: ...: Neumáticas>} == {<Categoria: ...: Neumáticas>}` | 1 |
| CP-163 | `test_filtrar_por_modelo` | M26 | M26: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAR001', 'PIN001'} | 2 |
| CP-164 | `test_filtrar_por_tamano` | M27 | M27: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAN001', 'MAR001'} | 2 |
| CP-165 | `test_filtrar_por_marca` | M28 | M28: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'PIN001', 'T...1', 'TOR001F'} | 4 |
| CP-166 | `test_filtrar_por_estado_de_stock[Sin stock-esperados0]` | M29 | M29: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'PIN001', 'TOR001F'} | 3 |
| CP-166 | `test_filtrar_por_estado_de_stock[Stock bajo-esperados1]` | M29 | M29: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAR001'} | 2 |
| CP-166 | `test_filtrar_por_estado_de_stock[Stock ideal-esperados2]` | M29 | M29: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAN001', 'TOR001'} | 3 |
| CP-167 | `test_buscar_por_nombre[-esperados2]` | M47 | M47: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} | 3 |
| CP-167 | `test_buscar_por_nombre[TORNI-esperados0]` | M30, M31 | M31: `AssertionError`: assert {'TOR001', 'TOR001F'} == {'MAN001', 'T...1', 'TOR001F'} | 2 |
| CP-167 | `test_buscar_por_nombre[martillo-esperados1]` | M30 | M30: `AssertionError`: assert set() == {'MAR001'} | 1 |
| CP-167 | `test_buscar_por_nombre[xyz-esperados3]` | M48 | M48: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == set() | 1 |
| CP-168 | `test_buscar_por_codigo[-esperados2]` | M47 | M47: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} | 3 |
| CP-168 | `test_buscar_por_codigo[R00-esperados1]` | M33, M34 | M33: `AssertionError`: assert set() == {'MAR001', 'T...1', 'TOR001F'} | 2 |
| CP-168 | `test_buscar_por_codigo[Tornillo-esperados3]` | M34 | M34: `AssertionError`: assert {'TOR001', 'TOR001F'} == set() | 1 |
| CP-168 | `test_buscar_por_codigo[tor001-esperados0]` | M32, M34 | M32: `AssertionError`: assert set() == {'TOR001', 'TOR001F'} | 2 |
| CP-169 | `test_los_filtros_se_combinan[filtros0-esperados0]` | M28 | M28: `AssertionError`: assert {'MAR001', 'PIN001'} == {'PIN001'} | 2 |
| CP-169 | `test_los_filtros_se_combinan[filtros1-esperados1]` | M18, M49 | M49: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'TOR001F'} | 3 |
| CP-169 | `test_los_filtros_se_combinan[filtros2-esperados2]` | M28, M29 | M28: `AssertionError`: assert {'MAN001', 'TOR001'} == {'MAN001'} | 2 |
| CP-169 | `test_los_filtros_se_combinan[filtros3-esperados3]` | M49 | M49: `AssertionError`: assert {'PIN001'} == set() | 1 |
| CP-170 | `test_total_de_resultados_con_filtros` | M28 | M28: `assert 5 == 3` | 4 |
| CP-171 | `test_opciones_de_los_filtros_solo_activas` | M35, M36, M37, M38, M39, M40 | M35: `assert {<Categoria: ...Herramientas>} == {<Categoria: ...Herramientas>}` | 1 |
| CP-172 | `test_al_filtrar_se_actualizan_las_opciones_de_subcategoria` | M19, M20, M41 | M41: `assert 'neumáticas' in '\n\n\n\n<div class="panel" id="tabla-productos">\n <div class="tabla-envoltorio">\n <table class="tabla">\n...v>\n \…` | 5 |
| CP-173 | `test_las_consultas_no_se_anuncian` | M44 | M44: `AssertionError`: assert [{'usuario': ...': True, ...}] == [] | 0 |
| CP-174 | `test_subcategoria_que_no_corresponde_se_descarta[filtros0-esperados0]` | M22 | M22: `AssertionError`: assert {'MAN001', 'MAR001'} == {'PIN001'} | 3 |
| CP-174 | `test_subcategoria_que_no_corresponde_se_descarta[filtros1-esperados1]` | M22 | M22: `AssertionError`: assert {'MAR001'} == set() | 2 |
| CP-174 | `test_subcategoria_que_no_corresponde_se_descarta[filtros2-esperados2]` | M51 | M51: `AssertionError`: assert {'MAN001', 'MAR001'} == {'MAN001', 'M...1', 'TOR001F'} | 4 |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros0-esperados0]` | M23 | M23: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} | 4 |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros1-esperados1]` | M23 | M23: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} | 7 |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros2-esperados2]` | M50 | M50: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} | 4 |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros3-esperados3]` | M50 | M50: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} | 4 |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros4-esperados4]` | M50 | M50: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} | 4 |
| CP-176 | `test_al_filtrar_se_reemplazan_los_desplegables_y_el_contador[filtros0-4 productos]` | M42, M43 | M42: `assert None` | 8 |
| CP-176 | `test_al_filtrar_se_reemplazan_los_desplegables_y_el_contador[filtros1-1 producto]` | M42, M43 | M42: `assert None` | 3 |

---

## 4. Resultado por mutación

| Mutación | Regla alterada | Archivo | CP que deberían detectarla | CP que la detectaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|---|
| M01 | la pantalla no exige sesión | `inventario.py` | CP-152 | CP-152 (1 caso) | Detectada | CP-152: `VariableDoesNotExist`: Failed lookup for key [email] in <SimpleLazyObject: <django.contrib.auth.models.AnonymousUser object at 0x000002024D60BA10>> |
| M02 | la pantalla no controla el permiso | `inventario.py` | CP-154 | CP-154 (1 caso) | Detectada | CP-154: `assert 'no tiene acceso' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) …` |
| M03 | el empleado no tiene el permiso de ver el inventario | `servicios.py` | CP-153 | CP-153, CP-155, CP-156, CP-157, CP-158, CP-159, CP-160, CP-161, CP-162, CP-163, CP-164, CP-165, CP-166, CP-167, CP-168, CP-169, CP-170, CP-171, CP-172, CP-174, CP-175, CP-176 (44 casos) | Detectada | CP-153: `AssertionError`: assert False is True |
| M04 | el gerente no tiene el permiso de ver el inventario | `servicios.py` | CP-153 | CP-153 (1 caso) | Detectada | CP-153: `AssertionError`: assert False is True |
| M05 | un rol sin el permiso puede ver el inventario | `servicios.py` | CP-153, CP-154, CP-155 | CP-153, CP-154, CP-155 (3 casos) | Detectada | CP-153: `AssertionError`: assert True is False |
| M06 | la página de sin acceso no lo informa | `sin_acceso.html` | CP-154 | CP-154 (1 caso) | Detectada | CP-154: `assert 'no tiene acceso' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) …` |
| M07 | el menú muestra el botón sin el permiso | `sidebar.html` | CP-155 | CP-155 (1 caso) | Detectada | CP-155: `assert ('data-etiqueta="inventario"' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta…` |
| M08 | el menú oculta el botón con el permiso | `sidebar.html` | CP-155 | CP-155 (1 caso) | Detectada | CP-155: `assert ('data-etiqueta="inventario"' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta…` |
| M09 | el filtro de plantilla no consulta el permiso | `permisos.py` | CP-155 | CP-155 (1 caso) | Detectada | CP-155: `assert ('data-etiqueta="inventario"' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta…` |
| M10 | la lista incluye los productos dados de baja | `inventario.py` | CP-156 | CP-156, CP-159, CP-160, CP-165, CP-166, CP-167, CP-168, CP-170, CP-172, CP-174, CP-175, CP-176 (17 casos) | Detectada | CP-156: `AssertionError`: assert {'BAJ001', 'M...1', 'TOR001F'} == {'MAN001', 'M...1', 'TOR001F'} |
| M11 | la página muestra más de 15 productos | `inventario.py` | CP-158 | CP-158 (1 caso) | Detectada | CP-158: `assert 16 == 15` |
| M12 | el total cuenta solo la página | `inventario.py` | CP-158 | CP-158 (1 caso) | Detectada | CP-158: `assert 15 == 16` |
| M13 | la lista no se ordena por nombre | `inventario.py` |  | — (0 casos) | **No detectada** | — |
| M14 | el precio no tiene el formato de la pantalla | `_tabla_productos.html` | CP-157 | CP-157 (1 caso) | Detectada | CP-157: `assert '2.240,00' in '\n\n\n\n<div class="panel" id="tabla-productos">\n <div class="tabla-envoltorio">\n <table class="tabla">\n... </div>\…` |
| M15 | la tabla no muestra el stock | `_tabla_productos.html` | CP-157 | CP-157 (1 caso) | Detectada | CP-157: `assert '>5<' in '<divclass="panel"id="tabla-productos"><divclass="tabla-envoltorio"><tableclass="tabla"><thead><tr><th>nombre</th><th>...-fi…` |
| M16 | la tabla no muestra el estado de stock | `_tabla_productos.html` | CP-157 | CP-157 (1 caso) | Detectada | CP-157: `assert 'stock bajo' in '\n\n\n\n<div class="panel" id="tabla-productos">\n <div class="tabla-envoltorio">\n <table class="tabla">\n... </div…` |
| M17 | el detalle no muestra la cantidad de reposición | `_tabla_productos.html` | CP-157 | CP-157 (1 caso) | Detectada | CP-157: `assert '37' in '\n\n\n\n<div class="panel" id="tabla-productos">\n <div class="tabla-envoltorio">\n <table class="tabla">\n... </div>\n\n</d…` |
| M18 | el filtro por tipo se ignora | `inventario.py` | CP-159, CP-169 | CP-159, CP-169 (3 casos) | Detectada | CP-159: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAN001', 'M...01', 'TOR001'} |
| M19 | la categoría no incluye sus subcategorías | `inventario.py` | CP-160, CP-161, CP-172 | CP-160, CP-161, CP-172, CP-175, CP-176 (5 casos) | Detectada | CP-160: `AssertionError`: assert {'TOR001', 'TOR001F'} == {'MAN001', 'M...1', 'TOR001F'} |
| M20 | la categoría no incluye el segundo nivel de subcategorías | `inventario.py` | CP-160, CP-172 | CP-160, CP-172, CP-175, CP-176 (4 casos) | Detectada | CP-160: `AssertionError`: assert {'MAN001', 'T...1', 'TOR001F'} == {'MAN001', 'M...1', 'TOR001F'} |
| M21 | se filtra por la categoría y no por la más específica | `inventario.py` | CP-161 | CP-161, CP-174 (3 casos) | Detectada | CP-161: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAN001', 'MAR001'} |
| M22 | una subcategoría se toma aunque no sea hija de la elegida | `inventario.py` | CP-174 | CP-174 (2 casos) | Detectada | CP-174: `AssertionError`: assert {'MAN001', 'MAR001'} == {'PIN001'} |
| M23 | una categoría dada de baja se toma como filtro | `inventario.py` | CP-175 | CP-175 (2 casos) | Detectada | CP-175: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| M24 | la subcategoría ofrece todas las subcategorías | `inventario.py` | CP-162 | CP-162 (1 caso) | Detectada | CP-162: `assert {<Categoria: ...: Neumáticas>} == {<Categoria: ...: Neumáticas>}` |
| M25 | la subcategoría 2 ofrece las hijas de la categoría | `inventario.py` | CP-162 | CP-162 (1 caso) | Detectada | CP-162: `assert [<Categoria: ...: Neumáticas>] == []` |
| M26 | el filtro por modelo se ignora | `inventario.py` | CP-163 | CP-163 (1 caso) | Detectada | CP-163: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAR001', 'PIN001'} |
| M27 | el filtro por tamaño se ignora | `inventario.py` | CP-164 | CP-164 (1 caso) | Detectada | CP-164: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'MAN001', 'MAR001'} |
| M28 | el filtro por marca se ignora | `inventario.py` | CP-165, CP-169, CP-170 | CP-165, CP-169, CP-170 (4 casos) | Detectada | CP-165: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'PIN001', 'T...1', 'TOR001F'} |
| M29 | el filtro por estado de stock se ignora | `inventario.py` | CP-166, CP-169 | CP-166, CP-169 (4 casos) | Detectada | CP-166: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'PIN001', 'TOR001F'} |
| M30 | la búsqueda por nombre distingue mayúsculas | `inventario.py` | CP-167 | CP-167, CP-169, CP-176 (4 casos) | Detectada | CP-167: `AssertionError`: assert set() == {'MAN001', 'T...1', 'TOR001F'} |
| M31 | la búsqueda por nombre exige que empiece con el texto | `inventario.py` | CP-167 | CP-167 (1 caso) | Detectada | CP-167: `AssertionError`: assert {'TOR001', 'TOR001F'} == {'MAN001', 'T...1', 'TOR001F'} |
| M32 | la búsqueda por código distingue mayúsculas | `inventario.py` | CP-168 | CP-168 (1 caso) | Detectada | CP-168: `AssertionError`: assert set() == {'TOR001', 'TOR001F'} |
| M33 | la búsqueda por código exige que empiece con el texto | `inventario.py` | CP-168 | CP-168 (1 caso) | Detectada | CP-168: `AssertionError`: assert set() == {'MAR001', 'T...1', 'TOR001F'} |
| M34 | la búsqueda por código busca en el nombre | `inventario.py` | CP-168 | CP-168 (3 casos) | Detectada | CP-168: `AssertionError`: assert set() == {'MAR001', 'T...1', 'TOR001F'} |
| M35 | la categoría ofrece las dadas de baja | `inventario.py` | CP-171 | CP-171 (1 caso) | Detectada | CP-171: `assert {<Categoria: ...Herramientas>} == {<Categoria: ...Herramientas>}` |
| M36 | la categoría ofrece también las subcategorías | `inventario.py` | CP-171 | CP-171 (1 caso) | Detectada | CP-171: `assert {<Categoria: ...ia: Pinturas>} == {<Categoria: ...Herramientas>}` |
| M37 | la marca ofrece las dadas de baja | `inventario.py` | CP-171 | CP-171 (1 caso) | Detectada | CP-171: `assert {<Marca: Bahc...Marca: Vieja>} == {<Marca: Bahc...rca: Stanley>}` |
| M38 | el modelo ofrece los dados de baja | `inventario.py` | CP-171 | CP-171 (1 caso) | Detectada | CP-171: `assert {<Modelo: B64...Modelo: Z900>} == {<Modelo: B64...Modelo: X100>}` |
| M39 | el tamaño ofrece los dados de baja | `inventario.py` | CP-171 | CP-171 (1 caso) | Detectada | CP-171: `assert {<Tamano: Chi...ano: Gigante>} == {<Tamano: Chi...mano: Grande>}` |
| M40 | el estado no ofrece todos los estados | `inventario.py` | CP-171 | CP-171 (1 caso) | Detectada | CP-171: `AssertionError`: assert {'Sin stock', 'Stock bajo'} == {'Sin stock',...'Stock ideal'} |
| M41 | al filtrar no se devuelven los desplegables de categoría | `_respuesta_filtrado.html` | CP-172 | CP-172, CP-176 (3 casos) | Detectada | CP-172: `assert 'neumáticas' in '\n\n\n\n<div class="panel" id="tabla-productos">\n <div class="tabla-envoltorio">\n <table class="tabla">\n...v>\n \…` |
| M42 | los desplegables devueltos no reemplazan a los anteriores | `_filtro_categorias.html` | CP-176 | CP-176 (2 casos) | Detectada | CP-176: `assert None` |
| M43 | al filtrar no se actualiza el contador | `_respuesta_filtrado.html` | CP-176 | CP-176 (2 casos) | Detectada | CP-176: `assert None` |
| M44 | la consulta se anuncia como operación | `inventario.py` | CP-173 | CP-173 (1 caso) | Detectada | CP-173: `AssertionError`: assert [{'usuario': ...': True, ...}] == [] |
| M45 | sin tipo elegido se muestran solo los empaquetados | `inventario.py` | CP-159 | CP-156, CP-159, CP-160, CP-165, CP-166, CP-167, CP-168, CP-170, CP-172, CP-174, CP-175, CP-176 (19 casos) | Detectada | CP-159: `AssertionError`: assert {'MAN001', 'M...01', 'TOR001'} == {'MAN001', 'M...1', 'TOR001F'} |
| M46 | la categoría elegida no incluye sus propios productos | `inventario.py` | CP-160 | CP-160, CP-161, CP-169, CP-172, CP-174, CP-175, CP-176 (9 casos) | Detectada | CP-160: `AssertionError`: assert {'MAN001', 'MAR001'} == {'MAN001', 'M...1', 'TOR001F'} |
| M47 | la búsqueda sin texto no muestra ningún producto | `inventario.py` | CP-167, CP-168 | CP-156, CP-158, CP-159, CP-160, CP-161, CP-163, CP-164, CP-165, CP-166, CP-167, CP-168, CP-169, CP-170, CP-172, CP-174, CP-175, CP-176 (29 casos) | Detectada | CP-167: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| M48 | la búsqueda por nombre sin coincidencias muestra todos | `inventario.py` | CP-167 | CP-167 (1 caso) | Detectada | CP-167: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == set() |
| M49 | la categoría descarta los demás filtros | `inventario.py` | CP-169 | CP-169 (2 casos) | Detectada | CP-169: `AssertionError`: assert {'MAN001', 'M...1', 'TOR001F'} == {'TOR001F'} |
| M50 | una marca, modelo o tamaño dado de baja se toma como filtro | `inventario.py` | CP-175 | CP-175 (3 casos) | Detectada | CP-175: `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| M51 | sin categoría elegida, la subcategoría se toma igual | `inventario.py` | CP-174 | CP-174 (1 caso) | Detectada | CP-174: `AssertionError`: assert {'MAN001', 'MAR001'} == {'MAN001', 'M...1', 'TOR001F'} |

---

## 5. Hallazgos

### 5.1 Las reglas antes sin cubrir ahora se detectan

| Mutación | Regla | La detecta |
|---|---|---|
| M16 | La tabla muestra el estado de stock. | CP-157, que ahora mira solo la tabla. |
| M38, M39 | El modelo y el tamaño ofrecen solo los activos. | CP-171, con Z900 y Gigante dados de baja en el inventario de prueba. |
| M22 | Una subcategoría que no corresponde se descarta. | CP-174. |
| M23 | Una categoría dada de baja no filtra. | CP-175. |
| M42, M43 | Al filtrar, los desplegables y el contador reemplazan a los de la pantalla. | CP-176. |
| M50 | Una marca, un modelo o un tamaño dado de baja no filtra (nueva regla). | CP-175. |

### 5.2 Mutación no detectada

**M13 (la lista se ordena por nombre).** Ningún caso lo verifica, como se decidió (D-94).

---

## 6. Conclusión

- **Los 50 casos del paso 2 fallan cuando se rompe la regla que verifican.** Con las fases rojas 20 y 21, cada caso tiene las dos evidencias.
- **50 de las 51 mutaciones se detectan.** La única que no corresponde a una regla que se decidió no verificar.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion5/catalogo.py` (M01 a M51), `mutacion5/ejecutar.py`, `mutacion5/res_MNN.xml` y `mutacion5/resultados.json`.
