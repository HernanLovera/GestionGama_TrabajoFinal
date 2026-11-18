# Pruebas: verificación por mutación, Inventario, ejecución 6

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): los filtros se actualizan sin recargar después del alta o la baja de una clasificación (D-103) |
| **Pruebas** | Los 18 casos nuevos (CP-177 a CP-180) que pasan en la [fase verde 24](Pruebas_FVerde_Inventario_24.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Fase roja** | [Pruebas_FRoja_Inventario_23.md](Pruebas_FRoja_Inventario_23.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_5.md](Pruebas_Mutacion_Inventario_5.md) (paso 2) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

Mismo método que las verificaciones anteriores:
1. Copia del proyecto con su propia base de prueba (`test_gamagestion_mutacion6`). Línea base: **144 casos pasan** en los dos archivos de pruebas de pantallas, entre ellos los 18 nuevos.
2. Cada mutación rompe una sola regla de la implementación de D-103.
3. Se corrieron las pruebas de los dos archivos y se registró qué casos pasaron a fallar. Después se restauró la copia.
4. Para cada caso se buscó al menos una mutación de su propia regla que lo haga fallar.

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_vistas_clasificaciones.py apps/inventario/tests/test_vistas_inventario.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Mutaciones ejecutadas | **11** |
| Detectadas | **11** |
| No detectadas | **0** |
| Casos verificados | **18** (4 CP) |
| Casos que fallan con una mutación de su propia regla | **18** |

---

## 3. Resultado por caso de prueba

| CP | Caso | Mutaciones de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-categoria]` | M01, M03 | M01: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-marca]` | M01, M03 | M01: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-modelo]` | M01, M03 | M01: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-tamano]` | M01, M03 | M01: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-categoria]` | M02, M03 | M02: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-marca]` | M02, M03 | M02: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-modelo]` | M02, M03 | M02: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-tamano]` | M02, M03 | M02: `assert None == 'clasificacionesActualizadas'` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-categoria]` | M04 | M04: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-marca]` | M04 | M04: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-modelo]` | M04 | M04: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-tamano]` | M04 | M04: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-categoria]` | M05 | M05: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-marca]` | M05 | M05: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-modelo]` | M05 | M05: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-tamano]` | M05 | M05: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` | 0 |
| CP-179 | `test_al_filtrar_se_reemplazan_marca_modelo_y_tamano` | M06, M07, M08, M09, M10 | M06: `assert None` | 0 |
| CP-180 | `test_la_pantalla_vuelve_a_filtrar_cuando_cambian_las_clasificaciones` | M11 | M11: `assert None` | 0 |

---

## 4. Resultado por mutación

| Mutación | Regla alterada | Archivo | CP que deberían detectarla | CP que la detectaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|---|
| M01 | el alta realizada no avisa | `clasificaciones.py` | CP-177 | CP-177 (4 casos) | Detectada | CP-177: `assert None == 'clasificacionesActualizadas'` |
| M02 | la baja realizada no avisa | `clasificaciones.py` | CP-177 | CP-177 (4 casos) | Detectada | CP-177: `assert None == 'clasificacionesActualizadas'` |
| M03 | el aviso tiene otro nombre | `clasificaciones.py` | CP-177 | CP-177 (8 casos) | Detectada | CP-177: `AssertionError`: assert 'clasificacionesCambiadas' == 'clasificacionesActualizadas' |
| M04 | el alta que no se realiza también avisa | `clasificaciones.py` | CP-178 | CP-178 (4 casos) | Detectada | CP-178: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` |
| M05 | la baja de una clasificación inexistente también avisa | `clasificaciones.py` | CP-178 | CP-178 (4 casos) | Detectada | CP-178: `assert 'HX-Trigger' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Trigger': 'clasificacionesActualizadas', 'X-Frame-Options': 'DEN…` |
| M06 | al filtrar no se devuelve la grilla de marca, modelo y tamaño | `_respuesta_filtrado.html` | CP-179 | CP-179 (1 caso) | Detectada | CP-179: `assert None` |
| M07 | la grilla devuelta no reemplaza a la de la pantalla | `_filtro_atributos.html` | CP-179 | CP-179 (1 caso) | Detectada | CP-179: `assert None` |
| M08 | la grilla devuelta ofrece las marcas dadas de baja | `inventario.py` | CP-179 | CP-179 (1 caso) | Detectada | CP-179: `assert 'vieja' not in '\n\n\n\n<di...s\n</span>\n'` |
| M09 | la grilla devuelta no conserva la marca elegida | `_filtro_atributos.html` | CP-179 | CP-179 (1 caso) | Detectada | CP-179: `assert None` |
| M10 | la respuesta al filtrar no trae las opciones de la grilla | `inventario.py` | CP-179 | CP-179 (1 caso) | Detectada | CP-179: `assert None` |
| M11 | el formulario de filtros no escucha el aviso | `inventario.html` | CP-180 | CP-180 (1 caso) | Detectada | CP-180: `assert None` |

---

## 5. Hallazgos

- **CP-178, que pasaba en la fase roja** porque verifica que algo no ocurra, falla cuando el alta que no se realiza (M04) o la baja de una clasificación inexistente (M05) también avisan. Con eso tiene su evidencia.
- **M08** (la grilla ofrece las marcas dadas de baja) también la detecta CP-171, que revisa las opciones de la página completa. Desde esta implementación, la página completa y la respuesta al filtrar usan las mismas opciones.

---

## 6. Conclusión

- **Los 18 casos nuevos fallan cuando se rompe la regla que verifican.** Con la fase roja 23, cada caso tiene las dos evidencias.
- **Se detectan las 11 mutaciones.**

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion6/catalogo.py` (M01 a M11), `mutacion6/ejecutar.py`, `mutacion6/res_MNN.xml` y `mutacion6/resultados.json`.
