# IMPL-100: el alta, la modificación y la baja de clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes (pantallas: alta, modificación y baja, con los correos al cliente) |
| **Tipo de cambio** | Paso 3 del plan del módulo de clientes: decisiones, pruebas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07/11/2026): las decisiones (con la imagen de la ventana del alta), las pruebas, la implementación con sus cambios (las vistas en `clientes.py`, la confirmación de inventario, el control común del estado) y el cierre del hueco de la mutación 5 |
| **Decisiones** | D-441 a D-453 (en [PRUEBAS_clientes_pantallas.md](../pruebas/PRUEBAS_clientes_pantallas.md)) |
| **Pruebas** | CP-863 a CP-889 (nuevos); CP-867, CP-883 y CP-884 (los botones Aceptar y Cancelar), CP-889 (paso 4), CP-871 y CP-880 (los mensajes) ajustados |
| **Documentación** | CU-109, CU-110, CU-111; CO-122 a CO-127 y sus DSS y DSD; RF-20, RF-21, RNF-10; las imágenes aportadas por el autor |

---

## 1. Qué se resolvió

La lista de clientes ya existía, pero no se podía registrar, modificar ni dar de baja a nadie. Ahora:

- **Alta:** el botón "Agregar cliente" abre la ventana de la imagen del autor, con Nombres, Apellido, DNI, Correo y Teléfono.
  - "Aceptar" valida y pide la confirmación: "¿Está seguro de que quiere dar de alta al cliente Carlos Benítez (28.456.789)?".
  - En la confirmación, "Cancelar" vuelve con los datos y "Aceptar" registra.
- **Modificación:** la misma ventana, con los datos actuales cargados y sin el DNI. La confirmación nombra al cliente con sus datos actuales.
- **Baja:** el tacho pide la confirmación, con el aviso de que el cliente deja de recibir promociones y de poder reservar. Si tiene reservas pendientes, la ventana las informa con sus códigos y no deja continuar.
- **Correos al cliente:**
  - al registrarlo, "Bienvenido a Gama"; al darlo de baja, "Baja de tu registro en Gama", con los textos del autor;
  - se envían en el momento, con 10 segundos de espera;
  - si el correo falla, la operación se mantiene y la pantalla avisa que el cliente no fue notificado.
- **Después de confirmar:** se recarga la pantalla con el mensaje arriba de la lista y se anuncia la operación. Una falla inesperada se informa y se anuncia como falla.
- **Botones según el permiso y el estado:** cada botón aparece solo con su permiso, y un cliente inactivo no tiene los botones de modificar ni de dar de baja.
- **Pautas:**
  - lo enviado lo controlan los formularios, con los mensajes del modelo;
  - los datos ocultos son los validados, y "Cancelar" vuelve a validar;
  - "Confirmar" valida otra vez lo recibido.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-441 | El flujo del alta, con la ventana de la imagen y el campo "Nombres". |
| D-442 | La modificación, igual al alta, sin el DNI y con los datos actuales. |
| D-443 | La baja, con el aviso de CU-111 y las reservas pendientes informadas con sus códigos. |
| D-444 | Los textos de las confirmaciones, con el DNI con puntos. |
| D-445 | Los mensajes de éxito, de la falla del correo y de la falla inesperada. |
| D-446 | Los correos al cliente, con los textos del autor; la configuración SMTP la hizo el autor. |
| D-447 | Los anuncios de las tres operaciones. |
| D-448 | Los tres permisos. |
| D-449 | El cliente se identifica por id; los mensajes del cliente inexistente o dado de baja. |
| D-450 | Los formularios con las reglas del modelo y los datos validados. |
| D-451 | Los nombres de las direcciones. |
| D-452 | La columna de acciones. |
| D-453 | Cómo se prueba. |

**En las respuestas y la revisión, el autor:**
- aportó la imagen de la ventana del alta;
- indicó que la modificación es igual al alta, con los datos precargados;
- indicó el flujo, igual a los otros módulos, y los textos de las confirmaciones;
- eligió "Nombres" para la etiqueta del campo;
- aprobó los mensajes y escribió el cuerpo del correo de bienvenida;
- preguntó qué hacía falta para enviar y recibir correos, y configuró él mismo el servidor SMTP;
- decidió:
  - reutilizar la confirmación de inventario (con sus botones Aceptar y Cancelar);
  - poner las vistas en `views/clientes.py`, junto con la lista;
  - hacer un método común del modelo (`controlar_estado`) para que el control del estado del cliente y sus mensajes estén escritos una sola vez;
- aprobó las funciones auxiliares de la vista y el cierre del hueco de la mutación 5.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan las 38: las ventanas no existían. | [Pruebas_FRoja_Clientes_5.md](../pruebas/Pruebas_FRoja_Clientes_5.md) |
| Implementación | Verificada en una copia: suite completa, `check`, `makemigrations --check` y hooks. Ajustada según el autor (vistas en `clientes.py`, confirmación de inventario, `controlar_estado`) y aplicada. | — |
| Fase verde | **2171 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_5.md](../pruebas/Pruebas_FVerde_Clientes_5.md) |
| Mutación | **27 de 29 detectados.** F02 es equivalente; F01 (el mensaje del dato vacío) muestra un hueco. | [Pruebas_Mutacion_Clientes_5.md](../pruebas/Pruebas_Mutacion_Clientes_5.md) |
| Fase roja del hueco | CP-871 falla con F01. | [Pruebas_FRoja_Clientes_6.md](../pruebas/Pruebas_FRoja_Clientes_6.md) |
| Fase verde | **2171 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_6.md](../pruebas/Pruebas_FVerde_Clientes_6.md) |
| Mutación | **28 de 29 detectados.** Sobrevive solo F02, equivalente. | [Pruebas_Mutacion_Clientes_6.md](../pruebas/Pruebas_Mutacion_Clientes_6.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/servicios.py` | Los permisos `clientes.alta_cliente`, `clientes.modificar_cliente` y `clientes.baja_cliente`. |
| `apps/clientes/urls.py` | Las diez direcciones del alta, la modificación y la baja. |
| `apps/clientes/forms.py` | `ClienteAltaForm` (con los mensajes del modelo y `agregar_errores`) y `ClienteModificacionForm` (sin el DNI). |
| `apps/clientes/models.py` | `controlar_estado(para_la_baja=False)`: el control del estado del cliente, que usan `modificar`, `dar_baja` y las vistas. |
| `apps/clientes/views/clientes.py` | **Las vistas del alta, la modificación y la baja**, junto con la lista.<br>**Sus funciones auxiliares:** `aviso`, `recargar`, `nombre_y_dni`, `cliente_a_operar`, `enviar_correo`, `formulario_del_alta` y `formulario_de_la_modificacion`. |
| `apps/clientes/templates/clientes/partials/_modal_cliente.html` (nuevo) | La ventana del alta y de la modificación. |
| `apps/clientes/templates/clientes/clientes.html` y `partials/_tabla_clientes.html` | El botón "Agregar cliente", los mensajes arriba de la lista y la columna de acciones. |
| Pruebas (nuevas) | `apps/clientes/tests/test_vistas_abm.py` (CP-863 a CP-889). |

La confirmación es la de inventario (`inventario/partials/_modal_confirmar.html`), y los avisos usan la ventana común (`partials/_modal_aviso.html`).

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes (no hay migraciones). |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **2171 pasan, 6 omitidas, ninguna falla.** |
| Memoria de la máquina | En la copia, dos corridas de la suite completa se cortaron por falta de memoria (`MemoryError` de pytest), sin fallas en las pruebas ya ejecutadas. Desde entonces la suite se corre en dos partes: todo salvo ventas, y ventas. |
| Base real | No se modificó. |
| Verificación manual | A cargo del autor. Hay que probar:<br>• dar de alta un cliente con un correo real (llega "Bienvenido a Gama"), con "Cancelar" en la confirmación;<br>• modificarlo;<br>• darlo de baja (llega "Baja de tu registro en Gama") y ver que queda Inactivo y sin botones;<br>• intentar dar de baja un cliente con una reserva pendiente. |

## 6. Para tener en cuenta

- **DSS de CU-110 y CU-111:** identifican al cliente por DNI; el sistema lo hace por id (D-449).
- **Siguiente:** el paso 4, la notificación de las promociones a los clientes con el enlace de reserva (CU-112, RNF-06).
