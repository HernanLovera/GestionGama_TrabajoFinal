# IMPL-067: ver y modificar los lotes (paso 11b)

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos (formulario, vistas, URL, pestaña por expiración, ventanas de los lotes y estilos); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/10/2026): decisiones, pruebas (con el refuerzo de CP-454) e implementación (con el aviso en rojo) |
| **Decisiones** | D-236 a D-244 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-449 a CP-466 (40 casos), en `apps/descuentos/tests/test_vistas_lotes.py` |
| **Documentación** | CU-97, CU-91, CO-103 a CO-106 y CO-110 y sus DSD, DSS de CU-91; RNF-05, RNF-07, RNF-10, RF-20, RF-21; D-157, D-159, D-160, D-166, D-184, D-235 |

---

## 1. Qué se resolvió

Es la segunda parte del paso 11. Abarca ver los lotes de un descuento por expiración (CU-97), lo que adelanta el paso 12 del plan, y modificarlos a mano (CU-91). Reemplaza la gestión de lotes anterior al trabajo con pruebas, que armaba la lista en el navegador y la enviaba como texto.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-236 a D-244).

- **Botón y aviso (D-236).** En la pestaña por expiración, "Ver (N)" cuenta los lotes y abre su ventana. Si faltan unidades por cargar, a su izquierda aparece un triángulo de advertencia con el texto "Faltan cargar N unidades". El autor eligió el color **rojo** después de verlo en una captura.
- **La ventana de los lotes (D-237).** Muestra el producto, su precio con y sin el descuento, sus unidades totales y los lotes. Tiene "Modificar lotes" solo con el permiso de cargar lotes.
- **La ventana de modificación (D-238).** "+" agrega un lote y suma los de la misma fecha, "-" lo quita, y las unidades por cargar se actualizan con cada cambio. Nada se guarda hasta "Confirmar". Abierta a mano, se puede cancelar.
- **Validaciones (D-239 y D-240).** Al agregar se valida el lote. Al confirmar se exigen todas las unidades, y el modelo vuelve a validar todo.
- **Permiso (D-241):** `descuentos.cargar_lotes`.
- **Avisos (D-242):** un descuento inexistente, dado de baja o por plazo informa que no existe.
- **Nombres (D-243).** "-" indica el lote por su identificador: el id de la base o uno provisorio `nuevo-N` que genera el servidor, como `quitarLote(id_lote)` del DSD de CO-105.
- **Lista en la sesión (D-244).** Para que no se pueda alterar desde el navegador, la lista se guarda en la sesión del servidor, una por descuento. El autor la prefirió a una lista por ventana, por ser más simple.

Mientras se revisaba este paso aparecieron dos problemas generales del sistema, que se resolvieron aparte:

- **Pedidos de HTMX sin sesión** (IMPL-066, `docs/general/`): mostraban la pantalla de inicio de sesión dentro de la ventana. Ahora llevan la página entera al inicio de sesión. Además, la sesión ahora dura 2 horas sin actividad.
- **Botones de HTMX fuera de un formulario sin token CSRF.** Por ejemplo, la cruz del alta automática del paso 9 recibe 403. Las ventanas de este paso envían el token desde su elemento raíz. El autor decidió corregirlo para todo el sistema poniendo el token en `base.html`; se hace a continuación, como corrección general.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 18 CP nuevos con su documentación y tres filas de cambios al TF (CO-110 y CU-91). Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md), sección 16 |
| Fase roja | En una copia con las URL nuevas como piezas vacías y `aplicar_lotes` vaciada: **38 de 40 casos fallan por su regla**. Los 2 que pasan son de "no ocurre" o de lo que ya existía. | [Pruebas_FRoja_Descuentos_14.md](../pruebas/Pruebas_FRoja_Descuentos_14.md) |
| Implementación | Verificada en una copia (1107 pasan) y aprobada, con el aviso en rojo. | — |
| Fase verde | **1107 pasan, 0 fallan, 10 omitidas**, repetida después de reforzar CP-454. | [Pruebas_FVerde_Descuentos_13.md](../pruebas/Pruebas_FVerde_Descuentos_13.md) |
| Mutación | 32 mutaciones, 32 detectadas. En la primera corrida M11 sobrevivió y se reforzó CP-454, con aprobación del autor (ver la conclusión del registro). | [Pruebas_Mutacion_Descuentos_13.md](../pruebas/Pruebas_Mutacion_Descuentos_13.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/views/lotes.py` (nuevo) | Ver el detalle debajo de la tabla. |
| `apps/descuentos/forms.py` | `LoteForm`: cantidad (mayor a 0, entera salvo en un fraccionado por peso, con hasta dos decimales, y no mayor que lo que falta) y fecha (DD/MM/AAAA, que exista y no anterior a hoy). Se quitaron `LotesForm`, `parsear_lotes` y dos importaciones sin uso. |
| `apps/descuentos/views/expiracion.py` | Se quitó la gestión de lotes anterior: `gestionar_lotes`, `confirmar_lotes`, `volver_lotes`, `aplicar_lotes`, `_contexto_lotes`, `_lotes_cargados`, su plantilla y las importaciones de `json` y `datetime`. |
| `apps/descuentos/views/__init__.py` y `urls.py` | Las vistas nuevas y sus 5 URL. Se quitaron `gestionar_lotes`, `confirmar_lotes` y `volver_lotes`. |
| `apps/descuentos/views/descuentos.py` y `_tabla_expiracion.html` | Las unidades por cargar de cada descuento. "Ver (N)" abre `ver_lotes`, con el triángulo de aviso cuando faltan unidades. |
| `_modal_ver_lotes.html` y `_modal_modificar_lotes.html` (nuevas) | Las dos ventanas. La de modificación envía el token CSRF con `hx-headers` desde su elemento raíz. Se eliminó `_modal_lotes.html`. |
| `static/css/descuentos.css` | El estilo del aviso, en rojo (`--accion-eliminar`). |
| `apps/usuarios/servicios.py` | Permiso `descuentos.cargar_lotes` (gerente y empleado). |
| Pruebas | Nuevo: `apps/descuentos/tests/test_vistas_lotes.py`. |

Lo que tiene `views/lotes.py`:

- **Ayudas:**
  - `descuento_para_lotes`: el permiso y que el descuento exista, sea por expiración y no esté dado de baja;
  - `clave_de_sesion`, `leer_lista` y `guardar_lista`: la lista en la sesión;
  - `unidades_por_cargar`: lo que falta cargar;
  - `ventana`: arma la ventana de modificación;
  - `sin_lista`: el aviso para volver a abrir la ventana.
- **Vistas:** `ver_lotes`, `modificar_lotes`, `agregar_lote`, `quitar_lote` y `aplicar_lotes`.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1107 pasan, 0 fallan, 10 omitidas** (fase verde 13). |
| Verificación manual | A cargo del autor: el texto del aviso al pasar el mouse, el "+" y el "-" de la ventana, y la cancelación. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-449 a CP-466 quedan aprobados a partir de la fase verde 13. Siguen pendientes CP-435 y CP-447, la carga de lotes al crear el descuento, que se resuelven en 11c.

## 7. Próximo paso

Primero, la corrección general del token CSRF en `base.html` (decisión del autor), que también arregla la cruz del alta automática del paso 9. Después, 11c, las aperturas automáticas de la carga de lotes:

- al crear el descuento de un producto con stock;
- al fraccionar, con la propuesta y los botones "Aceptar" y "Cargar a mano";
- DEP-07b real, para cuando exista pedidos.
