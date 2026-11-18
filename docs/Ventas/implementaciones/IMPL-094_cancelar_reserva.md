# IMPL-094: cancelar una reserva

| | |
|---|---|
| **Fecha** | 06/11/2026 a 07/11/2026 |
| **Módulo** | Gestión de ventas (modelo, permisos, vistas, plantillas y estilos de la cancelación de una reserva) |
| **Tipo de cambio** | Paso 10a del plan del módulo: decisiones, pruebas nuevas y ajustadas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (06/11/2026): decisiones, pruebas, implementación, los elementos nuevos y el cierre de los huecos de la mutación |
| **Decisiones** | D-405 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)) y D-406 a D-409 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-792 a CP-796 (modelo, sección 19); CP-797 a CP-804 (pantallas, sección 12); CP-781, CP-787 y CP-798 ajustados |
| **Documentación** | CU-81; CO-93 y CO-94; el DSS de CU-81 y los DSD de CO-93 y CO-94 |

---

## 1. Qué se resolvió

Las reservas pendientes de la pestaña "Reservas" se pueden cancelar:
- **El botón.** "Cancelar reserva" aparece solo en las reservas pendientes y solo para quien tiene el permiso de cancelar reservas. "Confirmar" sigue sin hacer nada hasta el paso 10b.
- **La ventana.** Muestra las dos columnas de "Ver productos" (los datos de la reserva y su lista de productos) y, debajo, la pregunta ¿Está seguro de que quiere cancelar la reserva RVA-…? La reserva quedará anulada y no se puede deshacer.
  - "Sí, cancelar" cancela la reserva.
  - "Volver" y la cruz cierran la ventana sin pedir nada al servidor.
- **La cancelación.** La reserva queda "Anulada", con su cliente, sus items y sus importes tal como estaban. El stock y los lotes no cambian, porque la reserva no aparta unidades.
  - La pantalla se recarga con la pestaña y los filtros que tenía y muestra Reserva RVA-… cancelada con éxito.
  - Se anuncia "Cancelación de reserva" con el código.
- **Los rechazos.** Una reserva anulada, confirmada o que no existe se informa en la ventana de aviso, tanto al pedir la ventana como al confirmar. Lo mismo si otro usuario la canceló o la confirmó mientras la ventana estaba abierta: la cancelación bloquea la reserva y la vuelve a controlar.
- **La falla inesperada.** La pantalla se recarga con No se pudo cancelar la reserva. Intente nuevamente., la reserva no cambia y se anuncia como no realizada.

El aviso al cliente (CU-81 paso 5) queda para el módulo de clientes (D-313).

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-405 | `reserva.cancelar()`: bloquea la reserva, la vuelve a leer y controla que siga pendiente; la deja "Anulada" sin cambiar nada más. Si se rechaza, la reserva queda con los datos de la base. |
| D-406 | El permiso `ventas.cancelar_reserva` (respuesta provisoria: gerente y empleado). Cualquier usuario con el permiso cancela cualquier reserva pendiente. |
| D-407 | El botón pide la ventana por `reservas/<pk>/cancelar/`; antes, la vista controla el permiso, que la reserva exista y que siga pendiente. |
| D-408 | La ventana, con las columnas de "Ver productos", la pregunta y los botones; la división de `_detalle_reserva.html` en las columnas compartidas y dos ventanas. |
| D-409 | La cancelación por `reservas/<pk>/cancelar/aplicar/`, solo con POST y el token, sin formulario; el éxito, los rechazos y la falla. |

**En las respuestas y la revisión, el autor:**
- confirmó que una reserva anulada o confirmada no se puede cancelar ni confirmar, y que los botones no aparecen;
- aprobó `reserva.cancelar()` con el bloqueo;
- preguntó por qué el permiso es "provisorio": lo es solo quién lo tiene, hasta que exista la gestión de roles;
- aprobó las plantillas `_modal_productos_reserva.html` y `_modal_cancelar_reserva.html`, y que `_detalle_reserva.html` quede solo con las columnas;
- aprobó el archivo `views/reservas.py` con `reserva_a_cancelar`, la clase de estilo `.reserva-cancelar` y que la cancelación guarde solo el estado;
- decidió dejar repetido en `ventas.html` el bloque de los mensajes para la pestaña de reservas;
- aprobó cerrar los huecos de la mutación 22 en CP-787 y CP-798.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja en el proyecto | Las 27 pruebas fallan: no existían `cancelar` ni las direcciones. | [Pruebas_FRoja_Ventas_30.md](../pruebas/Pruebas_FRoja_Ventas_30.md) |
| Fase roja en una copia con un esqueleto | 24 fallan, cada una por lo que verifica; 3 pasan, con su motivo. Se corrigieron dos verificaciones de la prueba de CP-797. | [Pruebas_FRoja_Ventas_31.md](../pruebas/Pruebas_FRoja_Ventas_31.md) |
| Implementación | Verificada en una copia: suite, `check`, `makemigrations --check` y hooks. Aprobada y aplicada. | — |
| Fase verde | **1972 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_22.md](../pruebas/Pruebas_FVerde_Ventas_22.md) |
| Mutación | **41 de 46 detectados.** C06 y C07 son equivalentes; W17 (el orden de los productos), V01 y P02 (la cruz de "Ver productos") muestran huecos. | [Pruebas_Mutacion_Ventas_22.md](../pruebas/Pruebas_Mutacion_Ventas_22.md) |
| Fase roja de los huecos | CP-798 falla con W17 y CP-787 con V01, V02 y P02. | [Pruebas_FRoja_Ventas_32.md](../pruebas/Pruebas_FRoja_Ventas_32.md) |
| Fase verde | **1972 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_23.md](../pruebas/Pruebas_FVerde_Ventas_23.md) |
| Mutación | **45 de 47 detectados.** Sobreviven solo C06 y C07, equivalentes. | [Pruebas_Mutacion_Ventas_23.md](../pruebas/Pruebas_Mutacion_Ventas_23.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `Reserva.cancelar()`. |
| `apps/usuarios/servicios.py` | El permiso `ventas.cancelar_reserva`. |
| `apps/ventas/views/reservas.py` (nuevo) | `reserva_a_cancelar` (el control común), `cancelar_reserva` (la ventana) y `aplicar_cancelacion_reserva` (la cancelación). |
| `apps/ventas/views/__init__.py`, `apps/ventas/urls.py` | Las vistas nuevas y sus dos direcciones. |
| `apps/ventas/views/ventas.py` | `PLANTILLA_PRODUCTOS_RESERVA` apunta a `_modal_productos_reserva.html`. |
| `_detalle_reserva.html` | Solo las dos columnas, sin el marco de la ventana. |
| `_modal_productos_reserva.html` (nuevo) | La ventana "Ver productos" de una reserva. |
| `_modal_cancelar_reserva.html` (nuevo) | La ventana de la cancelación. |
| `_tabla_reservas.html` | El botón "Cancelar reserva", con su dirección y según el permiso. |
| `ventas.html` | Los mensajes de las operaciones en la pestaña de reservas. |
| `static/css/ventas.css` | `.reserva-cancelar`: la parte de abajo de la ventana de la cancelación. |
| Pruebas | `apps/ventas/tests/test_reservas.py` y `test_vistas_cancelar_reserva.py` (nuevos); CP-781 y CP-787 en `test_vistas_reservas.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes: no hubo que migrar la base. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **1972 pasan, 6 omitidas, ninguna falla.** |
| Verificación manual | A cargo del autor:<br>• "Cancelar reserva" en una reserva pendiente: la ventana, "Volver" y la cruz;<br>• "Sí, cancelar": la recarga con la pestaña y los filtros, y el mensaje;<br>• que "Ver productos" se siga viendo igual;<br>• la ventana en una pantalla angosta.<br>Para verlo hacen falta reservas, que hoy solo se pueden cargar desde el admin o la consola. |

## 6. Para tener en cuenta

- **El bloqueo de la reserva** ordena también una cancelación y una confirmación simultáneas: la confirmación (paso 10b) tiene que bloquearla de la misma forma, y ahí se prueba ese caso.
- **El módulo de clientes** tiene que avisarle al cliente cuando se cancela su reserva (CU-81 paso 5).
- **Corrección pendiente, decidida por el autor** para antes de terminar el módulo de ventas: las listas que todavía leen los filtros directamente (ver IMPL-092 e IMPL-093).
- **Siguiente paso del plan:** 10b (confirmar una reserva) y después los pasos 11 y 12.
