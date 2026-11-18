# Pruebas — Fase verde 21 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 2, la lista del inventario (RF-05, CU-15 a CU-22), con el permiso de ver el inventario (DEP-08) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-152 a CP-173) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_20.md](Pruebas_FRoja_Inventario_20.md) (fase roja del paso 2) |
| **Cambio previo a esta ejecución** | Implementación del paso 2 (IMPL-033), aprobada por el autor: vista `inventario` (permiso, productos activos, filtros con los valores del modelo, categoría en cascada, búsqueda, 15 por página), plantillas `_filtro_categorias.html`, `_respuesta_filtrado.html` y `sin_acceso.html`, filtro de plantilla `tiene_permiso` para el menú y el permiso `inventario.ver_inventario`. También las correcciones de pruebas aprobadas por el autor (ver el resumen). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos (CP-152 a CP-173) |
|---|---|---|
| Casos ejecutados | **446** | **40** |
| Pasaron (`.`) | **434** | **40** |
| Fallaron (`F`) | **0** | **0** |
| Con error en la preparación (`E`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Se completó el ciclo rojo → verde del paso 2. Respecto de la fase roja 20:

- **Pasan los 40 casos nuevos**, que en la fase roja fallaban por su regla, salvo los 3 que verifican que algo no ocurra (sección 5.2 de la fase roja 20); su evidencia es la verificación por mutación.
- **Los casos anteriores no cambiaron:** siguen pasando los del modelo y los del paso 1, y se omiten las 12 integraciones con módulos todavía no implementados.
- Al implementar aparecieron tres errores en las pruebas, que en la fase roja no se vieron porque esos casos fallaban antes. Se corrigieron con la aprobación del autor; lo que verifican no cambió:
  - **CP-167:** al buscar "TORNI" por nombre, el resultado esperado omitía MAN001 ("Destornillador"), que contiene ese texto. Coincidir es el funcionamiento correcto: se agregó MAN001 al resultado esperado.
  - **CP-168:** al buscar "R00" por código, el resultado esperado omitía TOR001 y TOR001F, que contienen ese texto. Se agregaron al resultado esperado.
  - **CP-155:** el empleado y el cajero compartían el mismo cliente de pruebas, y la sesión del cajero pisaba la del empleado. El cajero usa ahora un cliente propio.

---

## 2. Tipos de error

No hubo pruebas con error.

---

## 3. Resultado por prueba (casos nuevos)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-152 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion` | `.` | PASÓ |
| CP-153 | Gerente y empleado pueden ver el inventario | `test_permiso_de_ver_el_inventario[cajero-False]` | `.` | PASÓ |
| CP-153 | Gerente y empleado pueden ver el inventario | `test_permiso_de_ver_el_inventario[empleado-True]` | `.` | PASÓ |
| CP-153 | Gerente y empleado pueden ver el inventario | `test_permiso_de_ver_el_inventario[gerente-True]` | `.` | PASÓ |
| CP-154 | Sin el permiso de ver el inventario | `test_sin_el_permiso_de_ver_el_inventario` | `.` | PASÓ |
| CP-155 | Botón del menú según el permiso | `test_boton_del_menu_segun_el_permiso[False]` | `.` | PASÓ |
| CP-155 | Botón del menú según el permiso | `test_boton_del_menu_segun_el_permiso[True]` | `.` | PASÓ |
| CP-156 | Lista completa de productos activos | `test_muestra_todos_los_productos_activos` | `.` | PASÓ |
| CP-157 | Datos de cada producto | `test_datos_de_cada_producto` | `.` | PASÓ |
| CP-158 | Paginación y total de resultados | `test_paginacion_y_total` | `.` | PASÓ |
| CP-159 | Filtrar por tipo | `test_filtrar_por_tipo[Empaquetado-esperados0]` | `.` | PASÓ |
| CP-159 | Filtrar por tipo | `test_filtrar_por_tipo[Fraccionado-esperados1]` | `.` | PASÓ |
| CP-159 | Filtrar por tipo | `test_filtrar_por_tipo[None-esperados2]` | `.` | PASÓ |
| CP-160 | Filtrar por categoría (incluye sus subcategorías) | `test_filtrar_por_categoria_incluye_sus_subcategorias[herramientas-esperados0]` | `.` | PASÓ |
| CP-160 | Filtrar por categoría (incluye sus subcategorías) | `test_filtrar_por_categoria_incluye_sus_subcategorias[pinturas-esperados1]` | `.` | PASÓ |
| CP-161 | Filtrar por subcategoría | `test_filtrar_por_subcategoria[None-esperados0]` | `.` | PASÓ |
| CP-161 | Filtrar por subcategoría | `test_filtrar_por_subcategoria[martillos-esperados1]` | `.` | PASÓ |
| CP-162 | Opciones de subcategoría en cascada | `test_opciones_de_subcategoria_en_cascada` | `.` | PASÓ |
| CP-163 | Filtrar por modelo | `test_filtrar_por_modelo` | `.` | PASÓ |
| CP-164 | Filtrar por tamaño | `test_filtrar_por_tamano` | `.` | PASÓ |
| CP-165 | Filtrar por marca | `test_filtrar_por_marca` | `.` | PASÓ |
| CP-166 | Filtrar por estado de stock | `test_filtrar_por_estado_de_stock[Sin stock-esperados0]` | `.` | PASÓ |
| CP-166 | Filtrar por estado de stock | `test_filtrar_por_estado_de_stock[Stock bajo-esperados1]` | `.` | PASÓ |
| CP-166 | Filtrar por estado de stock | `test_filtrar_por_estado_de_stock[Stock ideal-esperados2]` | `.` | PASÓ |
| CP-167 | Buscar por nombre | `test_buscar_por_nombre[-esperados2]` | `.` | PASÓ |
| CP-167 | Buscar por nombre | `test_buscar_por_nombre[TORNI-esperados0]` | `.` | PASÓ |
| CP-167 | Buscar por nombre | `test_buscar_por_nombre[martillo-esperados1]` | `.` | PASÓ |
| CP-167 | Buscar por nombre | `test_buscar_por_nombre[xyz-esperados3]` | `.` | PASÓ |
| CP-168 | Buscar por código | `test_buscar_por_codigo[-esperados2]` | `.` | PASÓ |
| CP-168 | Buscar por código | `test_buscar_por_codigo[R00-esperados1]` | `.` | PASÓ |
| CP-168 | Buscar por código | `test_buscar_por_codigo[Tornillo-esperados3]` | `.` | PASÓ |
| CP-168 | Buscar por código | `test_buscar_por_codigo[tor001-esperados0]` | `.` | PASÓ |
| CP-169 | Los filtros se combinan | `test_los_filtros_se_combinan[filtros0-esperados0]` | `.` | PASÓ |
| CP-169 | Los filtros se combinan | `test_los_filtros_se_combinan[filtros1-esperados1]` | `.` | PASÓ |
| CP-169 | Los filtros se combinan | `test_los_filtros_se_combinan[filtros2-esperados2]` | `.` | PASÓ |
| CP-169 | Los filtros se combinan | `test_los_filtros_se_combinan[filtros3-esperados3]` | `.` | PASÓ |
| CP-170 | Total de resultados con filtros | `test_total_de_resultados_con_filtros` | `.` | PASÓ |
| CP-171 | Los filtros ofrecen solo opciones activas | `test_opciones_de_los_filtros_solo_activas` | `.` | PASÓ |
| CP-172 | Al filtrar se actualizan las opciones de subcategoría | `test_al_filtrar_se_actualizan_las_opciones_de_subcategoria` | `.` | PASÓ |
| CP-173 | Las consultas no se anuncian | `test_las_consultas_no_se_anuncian` | `.` | PASÓ |

---

## 4. Próximo paso

Verificación por mutación del paso 2 y, con el acuerdo del autor, el paso 3: el alta de productos.
