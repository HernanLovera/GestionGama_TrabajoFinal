# Pruebas — Fase roja 21 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 2, lista del inventario. Pruebas que cubren las reglas que la [verificación por mutación 4](Pruebas_Mutacion_Inventario_4.md) mostró sin cubrir |
| **Pruebas** | `apps/inventario/tests/test_vistas_inventario.py`: CP-157 y CP-171 (ajustados) y CP-174 a CP-176 (nuevos), 12 casos |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_21.md](Pruebas_FVerde_Inventario_21.md) |
| **Cambios en el proyecto** | Se ajustaron CP-157 y el inventario de prueba de CP-171, se agregaron CP-174 a CP-176 y las decisiones D-101 y D-102, con la aprobación del autor. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas o ajustadas**.

---

## 1. Por qué se agregaron estas pruebas

La verificación por mutación 4 mostró siete reglas implementadas que ninguna prueba detectaba al romperlas. El autor pidió cubrirlas:

| Mutación | Regla | Prueba |
|---|---|---|
| M16 | La tabla muestra el estado de stock. CP-157 tampoco podía distinguir la marca, el modelo ni el tamaño, porque buscaba en la página completa, que los tiene en las opciones de los filtros. | CP-157 ajustado: pide solo la tabla, como al filtrar desde la pantalla. |
| M38, M39 | El modelo y el tamaño ofrecen solo los activos. | CP-171: el inventario de prueba suma un modelo (Z900) y un tamaño (Gigante) dados de baja. |
| M22 | Una subcategoría que no corresponde se descarta. | CP-174 (nuevo). |
| M23 | Una categoría dada de baja no filtra. | CP-175 (nuevo). Por decisión del autor (D-101), alcanza también a la marca, el modelo y el tamaño dados de baja. |
| M42, M43 | Al filtrar, los desplegables y el contador reemplazan a los de la pantalla. | CP-176 (nuevo), con la decisión D-102. |

---

## 2. Objetivo y método

**Qué es la fase roja.** En TDD, cada prueba se ejecuta antes de escribir el código y debe fallar porque la funcionalidad todavía no existe, con el error que corresponde a lo que verifica.

**Estado inicial.** Casi todo lo que verifican estas pruebas ya estaba implementado (paso 2). Para verlas fallar como al empezar, esas piezas se vaciaron en una copia del proyecto, igual que en las fases rojas 19 y 20:

| Pieza | Qué es | Archivo | Estado |
|---|---|---|---|
| P1 | Lectura de la cascada de categorías | `views/inventario.py` | Vaciada en la copia: cada nivel se toma tal como llega, sin comprobar que sea hijo del anterior ni que esté activo. |
| P2 | Opciones activas de los filtros | `views/inventario.py` | Vaciada en la copia: los filtros ofrecen todas las clasificaciones. |
| P3 | Marca, modelo, tamaño y estado de stock en la tabla | `_tabla_productos.html` | Vaciada en la copia: la tabla no los muestra. |
| P4 | Marca de reemplazo de los desplegables y del contador | `_filtro_categorias.html, _respuesta_filtrado.html` | Vaciada en la copia: llegan sin `hx-swap-oob`. |
| P5 | Ignorar la marca, el modelo y el tamaño dados de baja | `views/inventario.py` | **No implementada** (también en el proyecto): hoy se filtra por ellos. |

**Ejecuciones:**
1. En el proyecto, contra la implementación actual (sección 5.2).
2. En la copia, con las piezas vaciadas y su propia base de prueba (`test_gamagestion_roja21`): `pytest apps/inventario/tests/test_vistas_inventario.py -k "<las cinco pruebas>" --no-migrations --create-db`.

---

## 3. Resumen

| Dato | Estado inicial (copia) | Implementación actual (proyecto) |
|---|---|---|
| Casos ejecutados | **12** (5 CP) | **12** |
| Fallaron | **12** | **3** |
| Pasaron | **0** | **9** |

---

## 4. Resultado por caso de prueba (estado inicial)

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-157 | `test_datos_de_cada_producto` | P3 | FALLÓ | `assert 'stanley' in '\n\n\n\n<div class="panel" id="tabla-productos">\n <div class="tabla-envoltorio">\n <table class="tabla">\n... </select>\n </div>…` |
| CP-171 | `test_opciones_de_los_filtros_solo_activas` | P2 | FALLÓ | `assert {<Categoria: ...oria: Viejas>} == {<Categoria: ...ia: Pinturas>}` |
| CP-174 | `test_subcategoria_que_no_corresponde_se_descarta[filtros0-esperados0]` | P1 | FALLÓ | `AssertionError`: assert {'MAN001', 'MAR001'} == {'PIN001'} |
| CP-174 | `test_subcategoria_que_no_corresponde_se_descarta[filtros1-esperados1]` | P1 | FALLÓ | `AssertionError`: assert {'MAR001'} == set() |
| CP-174 | `test_subcategoria_que_no_corresponde_se_descarta[filtros2-esperados2]` | P1 | FALLÓ | `AssertionError`: assert {'MAN001', 'MAR001'} == {'MAN001', 'M...1', 'TOR001F'} |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros0-esperados0]` | P1 | FALLÓ | `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros1-esperados1]` | P1 | FALLÓ | `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros2-esperados2]` | P5 | FALLÓ | `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros3-esperados3]` | P5 | FALLÓ | `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| CP-175 | `test_clasificacion_dada_de_baja_no_filtra[filtros4-esperados4]` | P5 | FALLÓ | `AssertionError`: assert set() == {'MAN001', 'M...1', 'TOR001F'} |
| CP-176 | `test_al_filtrar_se_reemplazan_los_desplegables_y_el_contador[filtros0-4 productos]` | P4 | FALLÓ | `assert None` |
| CP-176 | `test_al_filtrar_se_reemplazan_los_desplegables_y_el_contador[filtros1-1 producto]` | P4 | FALLÓ | `assert None` |

---

## 5. Análisis

### 5.1 Los casos fallan por su regla

| Error | CP | Por qué corresponde a su regla |
|---|---|---|
| `'stanley' in …` | CP-157 | La tabla no muestra la marca (ni el modelo, el tamaño y el estado, que la prueba verifica después). Antes del ajuste, la prueba pasaba igual, porque la página completa tiene esos textos en las opciones de los filtros. |
| `assert {…Viejas…} == {…}` | CP-171 | Los filtros ofrecen las clasificaciones dadas de baja. |
| `{'MAN001', 'MAR001'} == {'PIN001'}` y similares | CP-174 | Se usa una subcategoría que no es hija de lo elegido en el nivel anterior (o que llega sin categoría). |
| `set() == {…}` | CP-175 | Se filtra por una clasificación dada de baja, que ningún producto activo tiene, en lugar de ignorarla. |
| `assert None` (búsqueda de `hx-swap-oob`) | CP-176 | Los desplegables y el contador llegan sin la marca que los hace reemplazar a los de la pantalla. |

### 5.2 Ejecución contra la implementación actual

En el proyecto, sin vaciar nada, fallan **3 casos**: `test_clasificacion_dada_de_baja_no_filtra[filtros2-esperados2]`, `test_clasificacion_dada_de_baja_no_filtra[filtros3-esperados3]`, `test_clasificacion_dada_de_baja_no_filtra[filtros4-esperados4]`. Son los de **marca, modelo y tamaño dados de baja** de CP-175 (pieza P5): la implementación actual filtra por ellos, y por eso no muestra ningún producto. Es la parte de D-101 que falta implementar. Los demás casos pasan, porque sus reglas ya estaban implementadas.

---

## 6. Conclusión

- **12 de los 12 casos fallan por su regla** en el estado inicial.
- **En el proyecto fallan 3**, que esperan la implementación de D-101 para la marca, el modelo y el tamaño.

**Próximo paso:** presentar al autor la implementación de lo que falta. Después, registrar la ejecución en `Pruebas_FVerde_Inventario_22.md` y repetir la verificación por mutación.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja21/vaciar.py`, `roja21/inicial.xml` (estado inicial), `roja21/actual.xml` (implementación actual) y `roja21/generar_reporte.py`.
