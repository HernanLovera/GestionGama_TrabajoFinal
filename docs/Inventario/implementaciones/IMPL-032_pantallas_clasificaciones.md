# IMPL-032: pantallas de clasificaciones (paso 1), anuncio de operaciones y permisos

| | |
|---|---|
| **Fecha** | 16/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); común; usuarios (punto de contacto) |
| **Tipo de cambio** | Pruebas nuevas, piezas vacías (fase roja) e implementación (fase verde), con verificación por mutación |
| **Aprobado por** | Autor del proyecto (16/10/2026): pruebas, fase roja, implementación y corrección de CP-149 |
| **Decisiones** | D-79 a D-89 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-128 a CP-151 (102 casos) |
| **Documentación** | CU-07 a CU-14, sus DSS, CO-09 a CO-24 y sus DSD, RF-20, RF-21, RNF-10, CU-117, CU-118 |

---

## 1. Qué se resolvió

El paso 1 del orden acordado para adaptar las pantallas: el alta y la baja de categorías, marcas, modelos y tamaños. Para hacerlo, también hacían falta dos piezas que usarán todas las operaciones del sistema:

- **El anuncio de operaciones.** Cada operación anuncia si se realizó o no, para que el módulo de notificaciones avise al usuario. Las operaciones no dependen de ese módulo, que todavía no existe.
- **Los permisos.** Cada operación consulta si el usuario tiene permiso para realizarla. Hasta que exista la gestión de roles, la respuesta es provisoria.

## 2. Decisiones del autor (D-79 a D-89)

| D | Decisión |
|---|---|
| D-79 | Anuncio de operaciones con la señal `operacion_realizada` y `ejecutar_operacion()`, en un módulo común (`apps/comun`). Los datos inválidos no se anuncian; si quien escucha falla, la operación no se deshace. |
| D-80 | Permisos con `tiene_permiso()` (DEP-08), uno por operación del sistema; respuesta provisoria según los actores de cada CU. |
| D-81 | La baja identifica la clasificación por id (corrección pendiente en el TF). |
| D-82 | Una categoría padre dada de baja o inexistente se rechaza como inexistente. |
| D-83 | Los textos de error no tienen que coincidir con los del DSD. |
| D-84 | Se mantiene la interfaz actual: modal con lista, campo con "+" para el alta y tacho en cada fila. |
| D-85 | Ver la lista solo requiere la sesión; el "+" y el tacho se ven siempre y, sin permiso, se informa en el modal que no tiene acceso. |
| D-86 | Baja en dos pedidos y dos URL: solicitar (verifica y muestra "¿Está seguro…?") y confirmar (con el id; baja lógica). |
| D-87 | Inexistente o dada de baja: se informa en el modal que no existe y se vuelve a la lista. |
| D-88 | Falla inesperada: se anuncia, y el modal informa que no se pudo, con la lista como estaba. |
| D-89 | Las pruebas verifican la página, la base y los anuncios; del contexto usan solo `form` e `items`. |

Otras decisiones del autor de este paso: los mensajes se muestran dentro del modal (HTMX no muestra las respuestas de error); el JavaScript del alta solo exige que el nombre no esté vacío; y **los comentarios del código explican lo que hace, sin referencias a la documentación**.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 24 CP, 102 casos, escritos solo a partir de la documentación y de las decisiones. Aprobados por el autor. Una primera versión, que se había armado junto con una implementación, se descartó. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En el proyecto: pruebas y piezas vacías (`ejecutar_operacion`, `tiene_permiso`, las vistas y URL de la baja). En una copia: el estado inicial del paso, con las vistas anteriores de la lista y del alta también vaciadas. **Los 102 casos fallan por su regla.** | [Pruebas_FRoja_Inventario_19.md](../pruebas/Pruebas_FRoja_Inventario_19.md) |
| Implementación | Código presentado al autor y aprobado (sección 4). | — |
| Fase verde | **394 pasan, 0 fallan, 12 omitidas** (los 292 del modelo, más los 102 nuevos). | [Pruebas_FVerde_Inventario_19.md](../pruebas/Pruebas_FVerde_Inventario_19.md) |
| Mutación | 43 mutaciones, 41 detectadas (las 2 restantes son equivalentes). **Los 102 casos fallan con una mutación de su propia regla.** | [Pruebas_Mutacion_Inventario_3.md](../pruebas/Pruebas_Mutacion_Inventario_3.md) |
| Refactorización | Se quitaron dos líneas que no cambiaban el resultado (las que mostraron las mutaciones equivalentes). **394 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_20.md](../pruebas/Pruebas_FVerde_Inventario_20.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/comun/__init__.py`, `apps/comun/operaciones.py` (nuevos) | La señal `operacion_realizada` y `ejecutar_operacion()`: ejecuta la operación y anuncia cómo terminó. Ante datos inválidos, deja pasar el error sin anunciarlo; ante una falla inesperada, la registra en el log, la anuncia y la deja pasar; ante el éxito, lo anuncia y devuelve el resultado. Usa `send_robust`. `apps/comun` es un paquete simple: no es una aplicación de Django. |
| `apps/usuarios/servicios.py` (nuevo) | `tiene_permiso()` y `PERMISOS_PROVISORIOS`: los permisos de alta y baja de las cuatro clasificaciones, para el gerente y el empleado. |
| `apps/inventario/forms.py` (solo clasificaciones) | Se quitó `clean_nombre`, que repetía y contradecía la regla del modelo (rechazaba también los nombres de las dadas de baja e ignoraba la jerarquía). `CategoriaForm` suma la categoría padre, opcional y solo con las activas. Los textos pasan de 60 a 30 caracteres. |
| `apps/inventario/views/clasificaciones.py` | Una vista por operación del DSS: lista (solo activas), alta, solicitud de baja y confirmación de baja (baja lógica con `dar_baja()`). Permisos y mensajes dentro del modal. Se eliminó `eliminar_clasificacion`, que borraba el registro de forma física. |
| `apps/inventario/urls.py` | Se quitó la URL de `eliminar_clasificacion`; las de la baja se habían agregado en la fase roja. |
| Plantillas (`_lista_clasificaciones.html`, `_clasificacion_en_uso.html`, `_modal_clasificaciones.html`) | Mensajes de éxito y de error; campo de categoría padre; máximo de 30 caracteres; el tacho abre la solicitud de baja; el aviso de "en uso" usa `cod_producto` y lista las subcategorías; el modal muestra la lista o lo que impide la baja. La confirmación reutiliza `_modal_confirmar.html`, sin cambios. |
| `static/js/clasificaciones.js` | El "+" se habilita con solo que el nombre no esté vacío (se quitó una restricción de caracteres que no estaba en la documentación). |
| `apps/inventario/tests/`, `apps/comun/tests/`, `apps/usuarios/tests/` | Las pruebas del paso 1 y los `__init__.py` de los paquetes de prueba nuevos. |

## 5. Problemas encontrados

| Problema | Solución |
|---|---|
| Se armaron las pruebas junto con una implementación, antes de que el autor las aprobara. | Se descartó todo y se volvió al orden acordado: solo pruebas, aprobación, fase roja, implementación. |
| Las pruebas buscaban, al principio, el enlace del tacho para saber si una clasificación estaba en la lista. | A pedido del autor, se usa la lista `items` y el atributo `baja` de cada clasificación. |
| CP-134 fallaba en la fase roja por no tener acceso a la base de pruebas, no por su regla. | Se agregó `db` a la prueba (aprobado por el autor). |
| La primera fase roja vaciaba solo las piezas nuevas, y 20 casos pasaban gracias a las vistas anteriores. | Se rehízo vaciando también las vistas anteriores, en una copia. |
| CP-149 (caso "inexistente") esperaba una lista equivocada; en la fase roja no se vio porque fallaba antes. | La lista esperada depende del caso (aprobado por el autor). |
| El primer catálogo de mutaciones no rompía algunas reglas (errores del formulario, confirmación, permisos del gerente y sin sesión). | Se agregaron las mutaciones C39 a C43. |

## 6. Refactorización

Las mutaciones C22 y C33 (equivalentes) mostraron que, en el alta y en la confirmación de la baja, la línea que volvía a armar el contexto después del éxito no cambiaba lo que ve el usuario: la lista se consulta recién al dibujar la página, y el formulario del contexto inicial ya está vacío. Con la aprobación del autor se quitaron las dos líneas, y en su lugar quedó un comentario que explica por qué no hace falta. La suite completa siguió pasando: **394 pasan, 0 fallan, 12 omitidas** ([fase verde 20](../pruebas/Pruebas_FVerde_Inventario_20.md)).

## 7. Resultado obtenido y estado de los casos de prueba

A pedido del autor se completaron, a partir de la fase verde 20, las columnas "Resultado obtenido" y "Estado de la prueba" de todos los casos, en los dos documentos de pruebas (que nunca se habían completado):

| Documento | Aprobados | Pendientes |
|---|---|---|
| [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md) (CP-01 a CP-127) | 118 | 9 (CP-106 a CP-112, CP-124 y CP-127: integraciones con módulos todavía no implementados) |
| [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) (CP-128 a CP-151) | 24 | 0 |

Se regeneraron con sus generadores (que ahora leen el resultado de cada CP de la última ejecución) y se verificó que solo cambiaron esas dos columnas.

## 8. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **394 pasan, 0 fallan, 12 omitidas** (fases verdes 19 y 20). |
| `ruff check` (archivos del paso) | Sin observaciones. Las dos de `urls.py` (líneas largas de las URL de productos) ya estaban. |

## 9. Próximo paso

Paso 2: la lista del inventario (consulta y filtros), con el acuerdo del autor.
