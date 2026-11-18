# IMPL-101: la notificación de las promociones a los clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes (el envío de las promociones y el enlace de reserva) y gestión de descuentos (cuándo se pide el envío) |
| **Tipo de cambio** | Paso 4 del plan del módulo de clientes: decisiones, pruebas, fases rojas, implementación (fases verdes), migración de la base y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07/11/2026): las decisiones (con los textos de los correos), la tabla `EnlaceReserva` (que el autor agregó al modelo relacional), las pruebas, la implementación con sus funciones y métodos nuevos, la migración de la base real y el cierre de los huecos de la mutación 7 |
| **Decisiones** | D-454, D-456 a D-464 (en [PRUEBAS_clientes_modelos.md](../pruebas/PRUEBAS_clientes_modelos.md)); D-455 (en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md)) |
| **Pruebas** | CP-890 a CP-895 (descuentos, sección 28), CP-896 a CP-907 (clientes, secciones 5 a 8), nuevos; CP-870 y CP-885 (los textos nuevos de los correos) y CP-897 y CP-899 (al cerrar los huecos), ajustados |
| **Documentación** | CU-112, CU-113 (precondición), CU-117; RNF-06, RNF-10; modelo relacional (`EnlaceReserva`) |

---

## 1. Qué se resolvió

Los clientes registrados no recibían ningún aviso de las promociones. Ahora:

- **Cuándo se avisa:** cada vez que un descuento empieza a aplicarse.
  - **Plazo:** el día de inicio, al darlo de alta dentro de sus fechas y al activarlo o reactivarlo.
  - **Expiración:** cuando entra un lote en la anticipación o un lote suma unidades, porque son más unidades para reservar. Pasa al correr los días, al cargar lotes y al cambiar los días de anticipación.
- **Qué se envía:** un correo a cada cliente activo, con los textos del autor. Lleva:
  - los productos con el precio original y el rebajado ("el kg" si el producto se vende por peso);
  - la fecha límite;
  - en una expiración, cada lote con sus unidades;
  - un enlace de reserva propio, de un solo uso y con 24 horas de vigencia.
- **El registro:** cada envío queda registrado en `EnlaceReserva`.
  - La base guarda la huella del código del enlace, no el código: una copia de la base no permite usar enlaces vigentes.
  - Los envíos que fallan también quedan registrados.
- **Las fallas:** si el correo a algún cliente falla, se sigue con los demás, y al final se avisa al gerente por correo (RNF-06) y con una notificación del sistema solo para él.
- **El anuncio:** al terminar se anuncia "X de Y clientes notificados".
- **En segundo plano:** el envío lo hace Celery, recién cuando se confirma la operación que lo pidió, para que la pantalla no espere.
- **Los correos de registro y de baja** tienen los textos nuevos del autor.

**La pantalla del enlace** se hace en el paso 5. Hasta entonces, el enlace de un correo real no abre nada.

**Antes de implementar se detectó un riesgo.** Las pruebas usaban la configuración de desarrollo, que manda las tareas al Redis real. Una prueba que confirma transacciones podía hacer que el worker ejecutara el envío contra la base real. El autor agregó `config/settings/pruebas.py`: en las pruebas, las tareas se ejecutan en el momento y nunca salen al Redis real.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-454 | El paso 4 en un solo paso. |
| D-455 | Cuándo descuentos pide la notificación (en el documento de descuentos). |
| D-456 | A cada cliente activo; sin clientes o si el descuento ya no se aplica, nada. |
| D-457 | El contenido del correo de promoción, con los textos del autor. |
| D-458 | Los textos nuevos de los correos de registro y de baja. |
| D-459 | `EnlaceReserva`, la huella del código, la dirección del enlace y el registro de los envíos. |
| D-460 | El envío en segundo plano, después de confirmar. |
| D-461 | Las fallas: el correo al gerente y la notificación solo para él. |
| D-462 | El anuncio "X de Y clientes notificados". |
| D-463 | El dato `solo_gerente` del anuncio. |
| D-464 | Cómo se prueba. |

**En las respuestas y la revisión, el autor:**
- pidió avisar también cuando entra un lote nuevo, y cuando un lote suma unidades;
- diseñó con el asistente la tabla `EnlaceReserva` y la agregó al modelo relacional. Aprobó:
  - guardar la huella del código;
  - la fecha de uso;
  - registrar los envíos que fallan;
- escribió y corrigió los textos de los tres correos (promoción, registro y baja) y del aviso al gerente;
- decidió respetar RNF-06 (el correo al gerente) y sumar una notificación del sistema solo para él;
- configuró la dirección del sistema (`URL_DEL_SISTEMA`), `ALLOWED_HOSTS` y la configuración de las pruebas;
- aprobó la implementación, la migración de la base real y el cierre de los huecos.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan las 22: 14 de la notificación (el archivo no cargaba), 6 de descuentos y 2 de los textos de los correos. | [Pruebas_FRoja_Clientes_7.md](../pruebas/Pruebas_FRoja_Clientes_7.md), [Pruebas_FRoja_Descuentos_29.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_29.md) |
| Configuración de las pruebas | El autor agregó `config/settings/pruebas.py`; verificado que las tareas se ejecutan en el momento y en memoria, y que la suite anterior sigue pasando. | — |
| Implementación | Verificada en una copia: suite completa, `check`, `makemigrations --check` y hooks. Aprobada y aplicada. | — |
| Migración de la base real | Respaldo y `migrate clientes` (0003). | Sección 5 |
| Fase verde | **2191 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_7.md](../pruebas/Pruebas_FVerde_Clientes_7.md), [Pruebas_FVerde_Descuentos_28.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_28.md) |
| Mutación | **Descuentos: 11 de 11. Clientes: 16 de 21.** C09, C10 y C16 son equivalentes; C06 (el "el kg" de un empaquetado por peso) y C08 (un producto dado de baja) muestran huecos. | [Pruebas_Mutacion_Clientes_7.md](../pruebas/Pruebas_Mutacion_Clientes_7.md), [Pruebas_Mutacion_Descuentos_28.md](../../Descuentos/pruebas/Pruebas_Mutacion_Descuentos_28.md) |
| Fase roja de los huecos | CP-897 y CP-899 fallan con C08 y C06. | [Pruebas_FRoja_Clientes_8.md](../pruebas/Pruebas_FRoja_Clientes_8.md) |
| Fase verde | **2191 pasan, 6 omitidas, ninguna falla** (las pruebas ajustadas pasan sin cambios en el código). | [Pruebas_FVerde_Clientes_8.md](../pruebas/Pruebas_FVerde_Clientes_8.md) |
| Mutación | **29 de 32** (los 11 de descuentos y los 21 de clientes, otra vez todos). C06 y C08 ahora se detectan; sobreviven solo C09, C10 y C16, equivalentes. | [Pruebas_Mutacion_Clientes_8.md](../pruebas/Pruebas_Mutacion_Clientes_8.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/models.py` | **Función nueva:** `pedir_notificacion` (llama al punto de contacto de clientes).<br>**Métodos nuevos de `DescPorExpiracion`:** `lotes_en_anticipacion` y `pedir_notificacion_si_suma`.<br>**Pedidos agregados:** en `DescPorPlazo.crear` y `activar`, y en `asociar_lotes` y `modificar` de la expiración.<br>`aplica_en` usa ahora `lotes_en_anticipacion`. |
| `apps/descuentos/tasks.py` | La tarea diaria pide la notificación cuando empieza un plazo y cuando entra un lote en la anticipación. |
| `apps/clientes/models.py` | El modelo `EnlaceReserva`. |
| `apps/clientes/migrations/0003_enlace_reserva.py` (nuevo) | La tabla. |
| `apps/clientes/servicios.py` (nuevo) | El punto de contacto `notificar_promocion`. |
| `apps/clientes/tasks.py` (nuevo) | **La tarea `enviar_promocion`.**<br>**Sus funciones auxiliares:** `anunciar`, `pesos`, `por_peso`, `precios`, `ultimo_dia`, `promocion_de_plazo`, `promocion_de_expiracion` y `avisar_al_gerente`. |
| `apps/clientes/views/clientes.py` | Los textos nuevos de los correos de registro y de baja. |
| Pruebas (nuevas) | `apps/clientes/tests/test_notificacion_promociones.py` y `apps/descuentos/tests/test_pedido_notificacion.py`. |

La configuración (`config/settings/pruebas.py`, `pytest.ini`, `URL_DEL_SISTEMA` en `base.py` y `ALLOWED_HOSTS`) la hizo el autor.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | 2191 pasan, 6 omitidas, ninguna falla (en dos partes, por la memoria de la máquina). |
| Migración de la base real | Con la autorización del autor:<br>• respaldo `GamaGestion/respaldos/gamagestion_antes_enlace_reserva_20261107.dump` (`pg_dump`, 37 tablas con datos);<br>• `manage.py migrate clientes`, que aplicó `0003_enlace_reserva` (tabla nueva).<br>No se modificó ningún dato. |
| Verificación manual | A cargo del autor, con el worker de Celery corriendo. Hay que probar:<br>• registrar un cliente con un correo real;<br>• activar un plazo que se aplique hoy, o cargar un lote dentro de la anticipación;<br>• comprobar que llega "Promoción disponible en Gama: …" con los datos y el enlace (que todavía no abre nada: es del paso 5). |

## 6. Para tener en cuenta

- **Cambio en el TF:** en RNF-06 y CU-112, además del correo, el gerente recibe una notificación del sistema (anotado en la sección 5 de [PRUEBAS_clientes_modelos.md](../pruebas/PRUEBAS_clientes_modelos.md)).
- **Modelo relacional:**
  - corregir `fecha_hora_envío` (lleva tilde) a `fecha_hora_envio`;
  - quitar la unicidad de `telefono_cliente` (pendiente del paso 1).
- **Módulo de notificaciones:** cuando exista, tiene que mostrar el anuncio "Clientes sin notificar" solo al gerente (dato `solo_gerente`).
- **Siguiente:** el paso 5, la pantalla del enlace y el alta de la reserva (CU-113, CU-79, RNF-09).
