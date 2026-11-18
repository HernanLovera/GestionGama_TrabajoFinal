# IMPL-034: cobertura de los hallazgos de la mutación 4, filtros dados de baja y comentarios sin referencias

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas y modelo); menú lateral |
| **Tipo de cambio** | Pruebas nuevas y ajustadas, fase roja, implementación (fase verde), verificación por mutación y actualización de comentarios |
| **Aprobado por** | Autor del proyecto (17/10/2026): cubrir con pruebas los hallazgos, decisión sobre los filtros dados de baja, pruebas, implementación y alcance de los comentarios |
| **Decisiones** | D-101 y D-102 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-157 y CP-171 (ajustadas), CP-174 a CP-176 (nuevas): 12 casos |
| **Documentación** | CU-15 a CU-22, RF-05 |

---

## 1. Qué se resolvió

La [verificación por mutación 4](../pruebas/Pruebas_Mutacion_Inventario_4.md) del paso 2 (IMPL-033) mostró siete reglas implementadas que ninguna prueba detectaba al romperlas. El autor pidió que existan pruebas para todas.

Al revisarlas apareció una diferencia en la implementación: una categoría dada de baja en el filtro se ignoraba, pero una marca, un modelo o un tamaño dado de baja filtraba igual, y entonces no se mostraba ningún producto. El autor decidió que en todos los casos se ignore (D-101).

Además, a pedido del autor, se actualizaron los comentarios antiguos de los archivos ya adaptados, para quitar las referencias a la documentación y corregir lo que estaba desactualizado.

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-101 | Una elección que no corresponde o que está dada de baja se ignora, como "Todas" en ese filtro o nivel de la cascada: una subcategoría que no es hija de lo elegido en el nivel anterior (o que llega sin categoría), y una categoría, subcategoría, marca, modelo o tamaño dado de baja. |
| D-102 | Al filtrar, la respuesta trae, además de la tabla, los desplegables de categoría y el contador ("N productos", o "1 producto"), marcados para reemplazar por su id (`filtro-categorias` y `contador-productos`) a los de la pantalla. Las pruebas verifican esa marca (`hx-swap-oob`). |

**Alcance de los comentarios:** solo los archivos de inventario ya adaptados (`models.py`, `inventario.css` y `sidebar.html`). Los demás se actualizan cuando su paso los adapte.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | CP-157 pide solo la tabla. El inventario de prueba suma un modelo (Z900) y un tamaño (Gigante) dados de baja, para CP-171. CP-174, CP-175 y CP-176 son nuevos. Aprobadas por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En una copia, con las piezas ya implementadas vaciadas: **12 de 12 casos fallan por su regla**. En el proyecto fallan 3, los de marca, modelo y tamaño dados de baja, que faltaba implementar. | [Pruebas_FRoja_Inventario_21.md](../pruebas/Pruebas_FRoja_Inventario_21.md) |
| Implementación | Un cambio en `aplicar_filtros` (sección 4), aprobado por el autor. | — |
| Fase verde | **444 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_22.md](../pruebas/Pruebas_FVerde_Inventario_22.md) |
| Mutación | 51 mutaciones, 50 detectadas; la restante es el orden, que se decidió no verificar (D-94). **Los 50 casos del paso 2 fallan con una mutación de su propia regla.** | [Pruebas_Mutacion_Inventario_5.md](../pruebas/Pruebas_Mutacion_Inventario_5.md) |
| Comentarios | Actualizados en tres archivos (sección 5). **444 pasan, 0 fallan, 12 omitidas.** | — |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/inventario.py` | En `aplicar_filtros`, la marca, el modelo y el tamaño se filtran solo si el id es de una clasificación activa; si no, se ignoran, como "Todas". Antes solo se ignoraba un valor que no fuera un número. |
| `apps/inventario/tests/test_vistas_inventario.py` | CP-157 ajustado, inventario de prueba ampliado y CP-174 a CP-176 nuevos. |

## 5. Comentarios actualizados

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | Se quitaron las referencias a la documentación, presentes en 101 renglones (CU, CO, D, RF, DEP, DSD, MR) de comentarios y docstrings. Donde la referencia explicaba algo (por ejemplo, `# DEP-07b` junto a la carga de lotes, o "number(12,2) del MR"), se reemplazó por la explicación. Las docstrings que habían quedado con renglones largos se reacomodaron. Se comprobó que el código, sin comentarios ni docstrings, quedó idéntico. |
| `static/css/inventario.css` | Se quitaron las referencias. La descripción de la pantalla ahora dice lo que muestra (la lista con sus filtros y búsqueda). |
| `templates/partials/sidebar.html` | Se quitaron las referencias. El comentario general explica que el botón de cada pantalla se muestra según su permiso (filtro `tiene_permiso`), y según `user.rol` en las pantallas que todavía no tienen su permiso. |

## 6. Problemas encontrados

| Problema | Solución |
|---|---|
| Tres de las siete reglas no se podían detectar con las pruebas como estaban: CP-157 buscaba en la página completa, que tiene esos textos en las opciones de los filtros, y el inventario de prueba no tenía modelos ni tamaños dados de baja. | CP-157 pide solo la tabla y se amplió el inventario de prueba (aprobado por el autor). |
| La implementación trataba distinto una categoría dada de baja que una marca, un modelo o un tamaño. | Decisión del autor (D-101) e implementación. |
| En la verificación 4, el script de mutación solo aceptaba nombres de mutación que empezaran con "C" (los del paso 1), y dos corridas parciales volvieron a ejecutar todo el catálogo. | Se detuvieron, se restauró la copia y se corrigió el filtro. Los resultados registrados son los de corridas completas y sin interrupciones. |
| El caso "subcategoría sin categoría" de CP-174 no tenía una mutación de su regla. | Se agregó M51. |

## 7. Resultado obtenido y estado de los casos de prueba

Se actualizaron, a partir de la fase verde 22, las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas. Solo cambiaron esas columnas:

| Documento | Aprobados | Pendientes |
|---|---|---|
| [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md) (CP-01 a CP-127) | 118 | 9 (integraciones con módulos todavía no implementados) |
| [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (CP-128 a CP-176) | 49 | 0 |

## 8. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **444 pasan, 0 fallan, 12 omitidas** (fase verde 22, y otra vez después de actualizar los comentarios). |
| `ruff check` (archivos modificados) | Sin observaciones. |

## 9. Próximo paso

Paso 3: el alta de productos, con el acuerdo del autor.
