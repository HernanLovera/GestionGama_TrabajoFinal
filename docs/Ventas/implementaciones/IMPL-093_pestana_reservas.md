# IMPL-093: la pestaña de reservas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas (modelo, formularios, vistas, plantillas y estilos de la pestaña de reservas) |
| **Tipo de cambio** | Paso 9b del plan del módulo: decisiones, pruebas nuevas y ajustadas, fases rojas, implementación (fases verdes), migración de la base y verificación por mutación |
| **Aprobado por** | Autor del proyecto (06/11/2026): decisiones, pruebas, implementación, los elementos nuevos y la migración de la base real |
| **Decisiones** | D-399 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)) y D-400 a D-404 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-575 (ajustado) y CP-777 (modelo, sección 4); CP-661 (reescrito) y CP-778 a CP-791 (pantallas, secciones 10 y 11) |
| **Documentación** | CU-122 a CU-125; CU-80 y CU-81 (las acciones); RF-15 |

---

## 1. Qué se resolvió

La pestaña "Reservas" de la pantalla de ventas deja de mostrar el aviso de que no está disponible:
- **La barra.** El título "Reservas" con el contador ("N reservas"), sin botones: las reservas se crean desde el módulo de clientes.
- **La lista.** Las columnas son código, fecha y hora, cliente (nombre y apellido), total, estado, "Ver productos (N)" y acciones.
  - La fila no se despliega.
  - Va de la más reciente a la más antigua, de a 15 por página.
- **Los filtros.** El estado (Todas, Pendientes, Confirmadas o Anuladas), el cliente (todos, también los dados de baja, como "Apellido, Nombre") y la búsqueda por código.
  - Se combinan entre sí y se cambian sin recargar la página.
  - Un valor inválido escrito en la dirección no da error: muestra "0 reservas".
- **Las acciones.** Las reservas pendientes tienen "Confirmar" y "Cancelar reserva", que todavía no hacen nada (pasos 10a y 10b); las demás muestran una raya.
- **"Ver productos".** Una ventana de dos columnas, como la de ventas: los datos de la reserva y su lista de productos tal como se reservaron, con el subtotal, los descuentos y el total.

Para mostrar el subtotal y los descuentos (CU-124 paso 5), la reserva pasa a guardarlos, como la venta. Es un cambio al modelo relacional, anotado como pendiente.

A diferencia de las otras listas del proyecto, los filtros se leen solo con un formulario (`FiltroReservasForm`), como piden los estándares del autor. Las otras listas se corrigen antes de cerrar el módulo.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-399 | La reserva guarda `subtotal` y `descuento_total`, como la venta: son obligatorios y no pueden ser negativos, y el total es el subtotal menos el descuento, en la validación y en la base. |
| D-400 | La pestaña "Reservas", con su barra, sus filtros y su lista. La pide el permiso de ver las ventas. |
| D-401 | Las columnas, el orden, las páginas y el mensaje sin resultados. El total se suma a lo acordado el 04/11, a pedido del autor. |
| D-402 | Las acciones de una reserva pendiente, sin acción hasta los pasos 10a y 10b. |
| D-403 | Los filtros, con `FiltroReservasForm`. |
| D-404 | La ventana "Ver productos" de una reserva, con su dirección y su plantilla. |

**En las respuestas y la revisión, el autor:**
- pidió el cliente solo con apellido y nombre, sin DNI, teléfono ni correo;
- eligió guardar el subtotal y el descuento como datos de la reserva, en lugar de calcularlos;
- pidió usar un formulario para los filtros, para respetar los estándares;
- pidió sumar la columna del total;
- aprobó los elementos nuevos (`FiltroReservasForm`, `mostrar_reservas`, `_tabla_reservas.html`, `_detalle_reserva.html` y `PLANTILLA_PRODUCTOS_RESERVA`);
- pidió que `VENTAS_POR_PAGINA` pase a llamarse `VENTAS_RESERVAS_POR_PAGINA`, porque la usan las dos listas;
- decidió dejar la restricción redundante del subtotal no negativo en la base, igual que en la venta.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja en el proyecto | 36 fallan y 174 con error en la preparación, todas porque la reserva no tenía los datos nuevos. | [Pruebas_FRoja_Ventas_27.md](../pruebas/Pruebas_FRoja_Ventas_27.md) |
| Fase roja en una copia con un esqueleto | 36 fallan, cada una por lo que faltaba implementar. Se corrigieron dos pruebas: la sesión vencida en la lista parcial (HTMX) y el filtro de estado leído como botones de opción. | [Pruebas_FRoja_Ventas_28.md](../pruebas/Pruebas_FRoja_Ventas_28.md) |
| Implementación | Verificada en una copia: suite, `check`, `makemigrations --check` y hooks. Aprobada y aplicada. | — |
| Migración de la base real | Respaldo y `migrate ventas` (0004). La base no tenía reservas. | Sección 5 |
| Fase verde | **1946 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_20.md](../pruebas/Pruebas_FVerde_Ventas_20.md) |
| Mutación | **56 de 61 detectados.** H01 (el título), H07 (el campo oculto de la pestaña) y U01 (la dirección de la ventana) muestran huecos; G03 y F08 son equivalentes. | [Pruebas_Mutacion_Ventas_20.md](../pruebas/Pruebas_Mutacion_Ventas_20.md) |
| Fase roja de los huecos | CP-661 falla con H01 y con H07; CP-790 falla con U01. | [Pruebas_FRoja_Ventas_29.md](../pruebas/Pruebas_FRoja_Ventas_29.md) |
| Fase verde | **1946 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_21.md](../pruebas/Pruebas_FVerde_Ventas_21.md) |
| Mutación | **59 de 61 detectados.** Sobreviven solo G03 y F08, equivalentes. | [Pruebas_Mutacion_Ventas_21.md](../pruebas/Pruebas_Mutacion_Ventas_21.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `Reserva`: `subtotal` y `descuento_total`; las restricciones `reserva_importes_no_negativos` (reemplaza a `reserva_precio_no_negativo`) y `reserva_total_igual_a_subtotal_menos_descuento`; `clean()` con el error en el precio total. |
| `apps/ventas/migrations/0004_reserva_subtotal_y_descuento.py` (nuevo) | Los dos datos y las restricciones. |
| `apps/ventas/forms.py` | `FiltroReservasForm`: el estado, el cliente y el código buscado. |
| `apps/ventas/views/ventas.py` | `mostrar_reservas` (la pestaña), `productos_reserva` (la ventana), `PLANTILLA_PRODUCTOS_RESERVA`; `VENTAS_POR_PAGINA` → `VENTAS_RESERVAS_POR_PAGINA`. |
| `apps/ventas/urls.py` | La dirección `reservas/<pk>/productos/`. |
| `ventas.html` | El título, el contador, los filtros y la lista de la pestaña de reservas. |
| `_respuesta_filtrado.html` | Responde con la lista de la pestaña que corresponde. |
| `_tabla_reservas.html` (nuevo) | La tabla de reservas con su paginación. |
| `_detalle_reserva.html` (nuevo) | La ventana de los productos de una reserva. |
| `static/css/ventas.css` | La etiqueta del estado pendiente, el código de la reserva y los botones de las acciones. |
| Pruebas | `apps/ventas/tests/test_vistas_reservas.py` (nuevo); CP-777 y los datos de CP-575 y CP-576 en `test_models.py`; las reservas de la pantalla y el subtotal y el descuento de `datos_reserva` en `conftest.py`; los datos de la reserva de CP-108 en inventario. CP-661 pasó de `test_vistas_ventas.py` a `test_vistas_reservas.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **1946 pasan, 6 omitidas, ninguna falla.** |
| Migración de la base real | Con la autorización del autor: respaldo `GamaGestion/respaldos/gamagestion_antes_subtotal_reserva_20261106.dump` (`pg_dump`, 37 tablas con datos) y `manage.py migrate ventas`, que aplicó `0004_reserva_subtotal_y_descuento`. No había reservas: no se modificó ningún dato. |
| Verificación manual | A cargo del autor:<br>• la pestaña "Reservas" con su título y su contador;<br>• cambiar el estado, el cliente y la búsqueda sin recargar la página;<br>• "Limpiar filtros";<br>• "Ver productos" de una reserva;<br>• los botones de una reserva pendiente (todavía sin acción);<br>• la pestaña en una pantalla angosta.<br>Para verlo hacen falta reservas, que hoy solo se pueden cargar desde el admin o la consola (las crea el módulo de clientes, o `poblar_ventas` en el paso 11). |

## 6. Para tener en cuenta

- **Modelo relacional:** queda pendiente agregar `subtotal` y `descuento_total` a `Reserva` (anotado en `Cambios_pendientes_documentacion.md` y en la sección 5 de [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)).
- **El módulo de clientes**, al crear una reserva, tiene que guardar el subtotal y el descuento como la suma de sus items. Esa regla abarca varias filas y se prueba ahí.
- **Corrección pendiente, decidida por el autor** para antes de terminar el módulo de ventas: las listas de inventario, descuentos y ventas pasan a leer los filtros con un formulario, como la de reservas, y los demás lugares que leen directamente lo enviado (ver IMPL-092).
- **Siguiente paso del plan:** 10a (cancelar una reserva), 10b (confirmarla) y después los pasos 11 y 12.
