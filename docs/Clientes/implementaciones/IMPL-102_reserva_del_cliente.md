# IMPL-102: la reserva del cliente desde el enlace

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes (la página del enlace y el alta de la reserva) y ventas (la fecha del lote en el item de la reserva) |
| **Tipo de cambio** | Paso 5 del plan del módulo de clientes: decisiones, pruebas, fases rojas, implementación (fases verdes), migración de la base y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07 y 08/11/2026): las decisiones (con las imágenes de la página y del mensaje final), las pruebas, la implementación con sus elementos nuevos, la migración de la base real, los casos agregados al revisar (CP-927 pasos 4 a 6, CP-935, CP-936 y CP-937), el ajuste de CP-583 y sacar dos líneas de resguardo |
| **Decisiones** | D-465 a D-478 (en [PRUEBAS_clientes_pantallas.md](../pruebas/PRUEBAS_clientes_pantallas.md)); D-479 a D-481 (en [PRUEBAS_clientes_modelos.md](../pruebas/PRUEBAS_clientes_modelos.md)) |
| **Pruebas** | CP-908 a CP-929 y CP-936 (pantallas), CP-930 a CP-935 y CP-937 (modelo), nuevos; CP-583 (ventas), ajustado |
| **Documentación** | CU-113, CU-79; CO-131 a CO-133 y sus DSD; RNF-09; modelo relacional (`ItemReserva`) |

---

## 1. Qué se resolvió

El enlace del correo de la promoción (IMPL-101) ahora abre una página del sistema, sin iniciar sesión, con la que el cliente reserva productos del descuento:

- **La página:** el título "Realizar reserva" y la línea de la promoción.
  - En un plazo, con la fecha límite.
  - En una expiración, con un renglón por cada lote que vence ("10 unidades de este producto vencerán el 12/11").
  - Debajo, la tabla con el precio, el descuento, el precio con descuento, lo disponible, la cantidad, el total de cada fila y la casilla para reservar.
  - El total de la fila y el de la reserva se actualizan mientras se escribe (`reservar.js`). El servidor nunca recibe esos totales: los calcula él.
- **Los controles del enlace,** al abrirlo y en cada paso:
  - un código que no existe, un correo que no salió o un cliente dado de baja: "El enlace no es válido.";
  - un enlace usado o vencido (más de 24 horas desde el envío);
  - una promoción que ya no está disponible.
- **La validación:** al menos un producto; una cantidad mayor a 0, entera salvo en lo que se vende por peso (hasta dos decimales), y no mayor que lo disponible. Si el precio o el porcentaje cambiaron desde que se abrió la página, la reserva no sigue y se muestra la tabla actual.
- **La confirmación** ("¿Estás seguro de que querés realizar la reserva?", con el total) y, al aceptar, el alta:
  - una reserva pendiente, con el descuento del correo;
  - en una expiración, un item por lote, desde el que vence primero, con la fecha de su lote;
  - el enlace queda usado;
  - el anuncio "Nueva reserva";
  - el mensaje "¡Listo, Carlos! Tu reserva RVA-… quedó registrada. Te esperamos en Gama para retirarla." y "Ya podés cerrar esta pestaña".
- **Cancelar** no gasta el enlace e informa hasta cuándo se puede volver a usar.
- **Las operaciones simultáneas:** el alta bloquea el enlace, el cliente y los productos. Así, dos envíos del mismo enlace, una reserva y la baja del cliente, o una reserva y una venta de sus productos se hacen de a una.
- **La regla nueva en ventas:** solo un item de reserva con descuento por expiración lleva la fecha de su lote, y siempre la lleva.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-465 | El paso 5 y las diferencias con la documentación (anotadas). |
| D-466 | La página, sin sesión ni barra lateral, y sus direcciones; el trato de vos. |
| D-467 | Los controles del enlace y sus mensajes. |
| D-468 | El encabezado: la promoción y los lotes. |
| D-469 | La tabla: columnas, productos, formato ($1.050,32, 20 %), valores iniciales, totales. |
| D-470 | El script de la página (solo muestra). |
| D-471 | El formulario y sus mensajes. |
| D-472 | Los datos de la promoción cambiaron (opción a). |
| D-473 | La confirmación. |
| D-474 | Después de registrar, y cuando no se puede registrar. |
| D-475 | Cancelar no gasta el enlace. |
| D-476 | El anuncio y la falla inesperada; sin correo al cliente. |
| D-477 | La seguridad de la página (HTTP en la red local, aceptado por el autor). |
| D-478 | Cómo se prueba. |
| D-479 | El alta de la reserva: siempre el descuento del correo, items por lote, una sola transacción con bloqueos. |
| D-480 | La fecha del lote en el item de la reserva. |
| D-481 | Las operaciones simultáneas. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan las 34: no existían las direcciones, `reservar` ni la fecha del lote. | [Pruebas_FRoja_Clientes_9.md](../pruebas/Pruebas_FRoja_Clientes_9.md) |
| Implementación en una copia | Pasan las del paso. La suite completa mostró dos fallas de CP-583 (ventas), que armaba un item de reserva con descuento por expiración sin la fecha del lote: el autor aprobó ajustarlo. La revisión de la cobertura llevó a sumar casos. | — |
| Fase roja de los casos agregados | CP-927 (pasos 4 a 6), CP-935 y CP-583: fallan las 10. | [Pruebas_FRoja_Clientes_10.md](../pruebas/Pruebas_FRoja_Clientes_10.md) |
| Error encontrado | CP-927 (paso 5): una cantidad enorme desbordaba el cálculo del total. Se corrigió en la copia. | Fase verde 9 |
| Aplicación y migración | La implementación, con respaldo de los archivos; la migración en la base real (sección 5). | — |
| CP-936 | Su fase roja, con un mutante. | [Pruebas_FRoja_Clientes_11.md](../pruebas/Pruebas_FRoja_Clientes_11.md) |
| Fase verde | **2231 pasan, 6 omitidas, ninguna falla**; CP-936 aparte (191 de clientes). | [Pruebas_FVerde_Clientes_9.md](../pruebas/Pruebas_FVerde_Clientes_9.md) |
| Mutación | **42 de 46.** F08, W10 y W11, equivalentes; M14 (no bloquea los productos), hueco. | [Pruebas_Mutacion_Clientes_9.md](../pruebas/Pruebas_Mutacion_Clientes_9.md) |
| Cierre del hueco | CP-937 detecta M14. El autor aprobó sacar las líneas de W10 y W11. | [Pruebas_FRoja_Clientes_12.md](../pruebas/Pruebas_FRoja_Clientes_12.md) |
| Fase verde | **475 pasan** (clientes y modelo de ventas). | [Pruebas_FVerde_Clientes_10.md](../pruebas/Pruebas_FVerde_Clientes_10.md) |
| Mutación | M14 detectado; **43 de 46**, con F08 equivalente y W10 y W11 sin código. | [Pruebas_Mutacion_Clientes_10.md](../pruebas/Pruebas_Mutacion_Clientes_10.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `ItemReserva.fecha_expiracion_lote` y su regla en la validación. |
| `apps/ventas/migrations/0005_item_reserva_fecha_lote.py` (nuevo) | La columna. |
| `apps/clientes/models.py` | **`EnlaceReserva`:** `vencimiento`, `abrir` (los controles del enlace y la oferta) y `reservar` (el alta).<br>**Funciones:** `oferta_del_descuento`, `por_peso` (traída de `tasks.py`), `disponible_texto`, `repartir_en_lotes` e `importes`. |
| `apps/clientes/forms.py` | `ReservaClienteForm`, con `cantidad_de` y `mostrado_de`. |
| `apps/clientes/views/clientes.py` | **Las vistas:** `reservar`, `confirmar_reserva`, `aplicar_reserva` y `cancelar_reserva`.<br>**Sus funciones:** `total_de_la_fila`, `encabezado_de_la_promocion`, `responder_reserva`, `mensaje_de_reserva` y `tabla_de_reserva`. |
| `apps/clientes/urls.py` | Las cuatro direcciones de `clientes/reservar/<código>/`. |
| `apps/clientes/tasks.py` | Importa `por_peso` de `models.py`. |
| Plantillas (nuevas) | `clientes/reservar.html`, `partials/_tabla_reserva.html` y `partials/_mensaje_reserva.html`; la confirmación es la de inventario. |
| `static/css/reservar.css` y `static/js/reservar.js` (nuevos) | El estilo y el script de la página. |
| Pruebas | **Nuevas:** `test_reserva_cliente.py` y `test_alta_reserva.py`.<br>**Ampliado:** `conftest.py` (los datos del paso).<br>**Ventas:** `test_models.py` (CP-583). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (en una copia). |
| `pytest` | Ver la sección 3. |
| Migración de la base real | Con la autorización del autor:<br>• respaldo `GamaGestion/respaldos/gamagestion_antes_item_reserva_fecha_lote_20261108.dump` (`pg_dump`, 38 tablas con datos);<br>• `manage.py migrate ventas` (`0005_item_reserva_fecha_lote`).<br>No se modificó ningún dato. |
| Verificación manual | A cargo del autor:<br>• abrir un enlace real desde el celular (en la misma red);<br>• marcar productos y cambiar cantidades: la cantidad se habilita y los totales cambian al escribir;<br>• confirmar y ver el mensaje final;<br>• volver a abrir el enlace: ya fue utilizado;<br>• Cancelar en otro enlace. |

## 6. Para tener en cuenta

- **Cambios en el TF:** anotados en [Cambios_pendientes_documentacion.md](../../../../Cambios_pendientes_documentacion.md):
  - CU-113, CU-79, CO-133 y RNF-09: no hay correo de respuesta;
  - las precondiciones de CO-131;
  - el DSD de CO-132;
  - `ItemReserva.fecha_expiracion_lote` en el modelo relacional.
- **La reserva no aparta unidades (D-312):** al confirmarla se vuelve a controlar el stock (pasos 10b a 10d de ventas, pendientes).
- **Con un dominio público,** usar HTTPS (D-477).
- **Siguiente:** cerrado el módulo de clientes, la corrección de las pautas en ventas y después las reservas (10b a 10d).
