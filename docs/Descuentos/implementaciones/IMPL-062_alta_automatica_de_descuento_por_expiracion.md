# IMPL-062: alta automática del descuento por expiración (paso 9)

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos (punto de contacto DEP-07a, formulario, vistas, URL y ventana); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/10/2026): decisiones, pruebas (con su agregado de CP-435) e implementación (sin cancelar con la tecla Escape) |
| **Decisiones** | D-219 a D-226 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)); sobre la base de D-216 y D-217 de la corrección de inventario ([IMPL-061](../../Inventario/implementaciones/IMPL-061_pedido_del_descuento_por_expiracion_en_el_alta.md)) |
| **Pruebas** | CP-423 a CP-434 (35 casos), CP-435 (omitida hasta el paso 11) y CP-111 de inventario (activada) |
| **Documentación** | CU-90, CU-119, CO-102 y su DSD, CU-91 (precondición), RNF-05, RNF-10, RF-20, RF-21, DEP-07a; D-76, D-149, D-153 a D-155 |

---

## 1. Qué se resolvió

El paso 9 del plan del módulo: el alta automática del descuento por expiración (CU-90). Al dar de alta un producto expirable en el inventario, la pantalla pide a descuentos la ventana del alta de su descuento (DEP-07a), que ya no lanza `NotImplementedError`. La ventana pide los datos, registra el descuento o lo cancela y, si el producto es fraccionable, sigue con el fraccionado.

Antes de este paso se corrigió el lado de inventario (IMPL-061): el modelo ya no pide el descuento dentro del alta y una falla de descuentos no deshace el producto.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-219 a D-226):

- **La ventana (D-219):** muestra el producto y pide nombre (vacío), porcentaje y días de anticipación. Un solo paso: "Confirmar" registra el descuento, como en el DSD de CO-102, y queda inactivo y sin lotes.
- **Permiso (D-220):** `descuentos.alta_descuento_expiracion`. Sin él, DEP-07a no devuelve una ventana y la ventana misma informa que no tiene acceso.
- **Validación (D-221):** cada error se informa en su campo.
- **Cancelar (D-222):** el botón "Cancelar" o la cruz.
- **Cadena (D-223):** después del paquete se pide el descuento del fraccionado, si es expirable y no tiene uno.
- **Mensajes, anuncio y lotes (D-224):** ver el documento de pruebas.
- **Avisos (D-225):** en la ventana de aviso común.
- **Nombres (D-226):** los de las URL y los campos.

Al revisar la implementación, el autor decidió además:

- **Registrar la carga de lotes como prueba.** Si el producto tiene stock, al crear su descuento se abre la carga de lotes. Queda como la prueba de integración **CP-435**, omitida hasta el paso 11 (D-224).
- **No cancelar con la tecla Escape.** No está en la documentación ni en las decisiones; se quitó de la propuesta, y `templates/base.html` no cambia. El comportamiento heredado de Escape (cierra cualquier ventana sin avisar) se tratará antes del paso 10.
- **Mensajes:** `messages.warning` para "No se creó…" (una decisión del usuario) y `messages.error` para "No se pudo crear…" (una falla), como en inventario.
- **Mutación M16:** aceptada como equivalente.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 13 CP nuevos (CP-423 a CP-435) y la activación de CP-111, con su documentación y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md), sección 14 |
| Fase roja | En una copia con las tres URL como piezas vacías y DEP-07a sin implementar: **35 de 35 casos fallan por su regla** (CP-435 omitida). | [Pruebas_FRoja_Descuentos_11.md](../pruebas/Pruebas_FRoja_Descuentos_11.md) |
| Implementación | Verificada en una copia; aprobada con el cambio del autor (sin Escape). | — |
| Fase verde | **1031 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Descuentos_10.md](../pruebas/Pruebas_FVerde_Descuentos_10.md) |
| Mutación | 25 mutaciones, 24 detectadas; M16 equivalente (doble validación de los días de anticipación). | [Pruebas_Mutacion_Descuentos_10.md](../pruebas/Pruebas_Mutacion_Descuentos_10.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/servicios.py` | DEP-07a (`solicitar_descuento_expiracion(usuario, producto)`): sin el permiso devuelve `None`; con él, la dirección de la ventana del producto. |
| `apps/usuarios/servicios.py` | Permiso `descuentos.alta_descuento_expiracion` (gerente y empleado). |
| `apps/descuentos/forms.py` | `DescPorExpiracionForm` (independiente): nombre (hasta 50), porcentaje (1 a 99) y días de anticipación (2 o más), con `agregar_errores`. |
| `apps/descuentos/views/expiracion.py` | Una sección nueva al final, separada del código anterior del alta manual (paso 10). Contiene: `producto_para_alta_expiracion` (permiso y producto admitido, o el aviso que corresponde) y `terminar_alta_expiracion` (sigue con la ventana del fraccionado o recarga la pantalla). También las vistas `alta_automatica_expiracion`, `aplicar_alta_automatica_expiracion` (con `ejecutar_operacion` y `DescPorExpiracion.crear`) y `cancelar_alta_automatica_expiracion`. |
| `apps/descuentos/urls.py` | `expiracion/producto/<id>/alta/`, `…/alta/aplicar/` y `…/alta/cancelar/`. |
| `_modal_alta_automatica_expiracion.html` (nueva) | La ventana: el producto, los tres campos, "Confirmar" y "Cancelar". La cruz envía la cancelación. |
| Pruebas | Nuevo: `apps/descuentos/tests/test_vistas_alta_expiracion.py`. CP-424 en `test_servicios.py`. CP-111 activada en `apps/inventario/tests/test_vistas_alta_producto.py`. |
| Documentación | DEP-07a y la tabla de pruebas en `Dependencias_externas_inventario.md`; CP-111 aprobada en el documento de pantallas de inventario. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1031 pasan, 0 fallan, 9 omitidas** (fase verde 10). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-423 a CP-434, aprobados a partir de la fase verde 10, y también CP-111 de inventario. CP-435 queda pendiente hasta el paso 11.

## 7. Próximo paso

Antes del paso 10, tratar con el autor el comportamiento de la tecla Escape en las ventanas (código heredado de `templates/base.html`). Después, el paso 10 del plan: el alta manual del descuento por expiración (CU-119, CO-134 y CO-135), con su botón según el permiso de D-220.
