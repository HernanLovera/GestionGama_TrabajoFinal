# IMPL-070: carga automática de los lotes al crear el descuento (paso 11c-1)

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos (servicio DEP-07b, vistas de los lotes y del alta del descuento por expiración, URL y ventana de los lotes) |
| **Tipo de cambio** | Pruebas nuevas y modificadas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/10/2026): decisiones, pruebas, la corrección de CP-479 e implementación |
| **Decisiones** | D-250 a D-255 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-476 a CP-482 (nuevos); CP-435 y CP-447 (activados); CP-427, CP-429, CP-431, CP-432, CP-441, CP-442 y CP-444 (esperado corregido) |
| **Documentación** | CU-90, CU-91, CU-119, RNF-05, DEP-07b; D-72, D-223, D-224, D-231, D-234, D-244, D-246 |

---

## 1. Qué se resolvió

Es la primera parte del paso 11c (D-255). Cuando el sistema pide la carga de los lotes (CU-91), la ventana se abre sola y no se puede cerrar (RNF-05). DEP-07b deja de lanzar `NotImplementedError`. Al crear el descuento por expiración de un producto con stock, con el alta automática o con la manual, se abre la carga de sus lotes. Las pruebas que el paso 9 y el paso 10 dejaron omitidas (CP-435 y CP-447) quedan activas.

La segunda parte (11c-2) es la carga al fraccionar, con la propuesta y los botones "Aceptar" y "Cargar a mano".

## 2. Decisiones del autor

- **D-250. La ventana automática.** Es la de modificar los lotes, abierta desde `cargar_lotes`, sin la cruz ni "Cancelar".
  - El título es "Cargar lotes de N".
  - La nota dice "Cargue las N unidades restantes para continuar"; el texto lo eligió el autor.
  - Que es automática se guarda con la lista en la sesión.
- **D-251. DEP-07b redefinido.** El contrato pasa a ser `solicitar_carga_de_lotes(request, producto, propuesta=None)`, la opción a del autor: lo que necesita la ventana se guarda en la sesión.
- **D-252. Al crear el descuento con stock** se abre la carga.
  - En el alta automática, después de los lotes sigue la ventana del fraccionado o la recarga.
  - En el alta manual, recarga.
  - Lo que sigue lo deja anotado el alta en la sesión.
- **D-253.** Sin el permiso de cargar lotes o sin stock, no se abre la carga y el pedido sigue como antes.
- **D-254. Unidades sin cargar.** Si se abandona la página, las unidades quedan por cargar. Cuando exista el módulo de notificaciones, se notificará a todos los usuarios. Está pendiente, sin pruebas en este paso.
- **D-255.** El paso 11c se divide en 11c-1 y 11c-2.

En "Cambios a realizar en la documentación del TF" se agregan dos filas:

- en CU-91, el disparador del descuento creado sobre un producto con stock;
- en RNF-05, la notificación de las unidades sin cargar.

En [Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md) se actualiza el contrato de DEP-07b.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 7 CP nuevos, 2 activados y 7 con el esperado corregido: el producto de prueba tiene stock, así que ahora la respuesta lleva a la carga en lugar de recargar. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md), secciones 14, 15 y 17 |
| Fase roja | Se hizo en una copia con piezas vacías: la dirección `cargar_lotes` vacía y DEP-07b devolviendo `None`. **24 casos fallan por su regla**; pasan los de "no ocurre" (CP-476 sin corresponder, CP-481 y CP-482). | [Pruebas_FRoja_Descuentos_16.md](../pruebas/Pruebas_FRoja_Descuentos_16.md) |
| Implementación | Verificada en una copia y aprobada. En la verificación, el caso "sin sesión" de CP-479 esperaba la redirección normal; el sistema responde según D-246, porque es un pedido de HTMX. El autor aprobó corregir el esperado y se repitió la fase roja. | — |
| Fase verde | **1129 pasan, 0 fallan, 8 omitidas** (antes eran 10: CP-435 y CP-447 se activaron). | [Pruebas_FVerde_Descuentos_15.md](../pruebas/Pruebas_FVerde_Descuentos_15.md) |
| Mutación | 16 mutaciones, 16 detectadas, cada una por un caso de su regla. | [Pruebas_Mutacion_Descuentos_15.md](../pruebas/Pruebas_Mutacion_Descuentos_15.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/servicios.py` | DEP-07b devuelve la dirección de `cargar_lotes`, o `None` si no hay un descuento sin dar de baja, falta el permiso o no hay unidades por cargar. `propuesta` se usará en 11c-2. |
| `apps/descuentos/views/lotes.py` | Ver el detalle debajo de la tabla. |
| `apps/descuentos/views/expiracion.py` | Ver el detalle debajo de la tabla. |
| `apps/descuentos/urls.py` | `expiracion/<pk>/lotes/cargar/` → `cargar_lotes`. |
| `_modal_modificar_lotes.html` | En modo automático: el título "Cargar lotes de N", sin la cruz ni "Cancelar", y la nota de las unidades restantes mientras falten. |
| Pruebas | `test_servicios.py` (CP-476), `test_vistas_lotes.py` (sección 17), `test_vistas_alta_expiracion.py` y `test_vistas_alta_manual_expiracion.py` (las ayudas `lleva_a_los_lotes` y `cargar_lotes`, y los casos nuevos, activados y corregidos). |

En `apps/descuentos/views/lotes.py`:

- **Vista nueva:** `cargar_lotes`.
- **Ayudas nuevas, aprobadas por el autor:**
  - `abrir_ventana`: la comparten `modificar_lotes` y `cargar_lotes`;
  - `anotar_al_terminar`: anota en la sesión lo que sigue a la carga.
- **`guardar_lista`:** conserva el modo y lo anotado con cada "+" y "-".
- **`aplicar_lotes`:** al terminar lleva a lo anotado; si no hay nada, recarga. Ante una falla inesperada, informa que no se pudo y sigue igual con lo anotado.

En `apps/descuentos/views/expiracion.py`:

- **`terminar_alta_expiracion`:** recibe el pedido y el descuento creado. Si corresponde, lleva primero a la carga de lotes y deja anotada la ventana del fraccionado.
- **El alta manual:** si corresponde, lleva a la carga y deja anotado que al terminar se recarga.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1129 pasan, 0 fallan, 8 omitidas** (fase verde 15). |
| Verificación manual | A cargo del autor. Dar de alta un producto expirable con stock: después del alta del descuento se abre la carga, sin cruz ni "Cancelar". Si tiene fraccionado, después de los lotes se abre la ventana del descuento del fraccionado. Probar también el alta manual desde la pantalla de descuentos. |

## 6. Resultado obtenido y estado de los casos de prueba

Desde la fase verde 15 quedan aprobados:

- CP-476 a CP-482;
- CP-435 y CP-447;
- CP-427, CP-429, CP-431, CP-432, CP-441, CP-442 y CP-444.

## 7. Próximo paso

Paso 11c-2, la carga de lotes al fraccionar:

- la propuesta, con "Aceptar" y "Cargar a mano";
- el uso de `propuesta` en DEP-07b;
- la pantalla de fraccionar del inventario, que activa CP-268.
