# IMPL-098: el modelo de cliente

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes (modelo y base: `Cliente`) |
| **Tipo de cambio** | Paso 1 del plan del módulo de clientes: decisiones, pruebas, fases rojas, implementación (fases verdes), migración de la base y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07/11/2026): el plan del módulo, las decisiones, las pruebas, la implementación, la migración de la base real y el cierre de los huecos de la mutación 1 |
| **Decisiones** | D-422 a D-433 (en [PRUEBAS_clientes_modelos.md](../pruebas/PRUEBAS_clientes_modelos.md)) |
| **Pruebas** | CP-825 a CP-849 (nuevos); CP-828 (paso 4) y CP-841 (el cliente en memoria) ajustados al cerrar los huecos |
| **Documentación** | CU-109, CU-110, CU-111; CO-123 a CO-127 y sus DSD; RNF-08; modelo relacional (`Cliente`) |

---

## 1. Qué se resolvió

La tabla `Cliente` existía desde el paso 1 de ventas, pero solo con sus columnas: no tenía reglas ni operaciones. Ahora:

- **cada dato tiene sus reglas**, con los mensajes aprobados por el autor:
  - nombre y apellido: letras (con tildes, ñ y ü) y espacios, hasta 50 caracteres;
  - DNI: 7 u 8 dígitos del 0 al 9, sin empezar con 0;
  - teléfono: entre 10 y 15 dígitos;
  - correo: formato nombre@dominio.extensión, sin "localhost" ni una dirección IP, hasta 100 caracteres;
- **el DNI es único**, también frente a un cliente dado de baja, y el error nombra al cliente que lo tiene. Dos altas simultáneas con el mismo DNI dejan un solo cliente, y la segunda recibe el mismo error;
- **el teléfono deja de ser único**: el modelo relacional lo marcaba así por error;
- **las operaciones**, todas sin los espacios de los extremos:
  - `Cliente.crear(...)` registra al cliente;
  - `cliente.modificar(...)` cambia todo menos el DNI;
  - `cliente.reservas_pendientes()` devuelve las reservas pendientes;
  - `cliente.dar_baja()` lo da de baja de forma lógica, conservando sus datos, sus reservas y sus ventas;
- **el estado del cliente se controla**:
  - no se modifica ni se da de baja un cliente dado de baja;
  - la baja se rechaza si tiene reservas pendientes, listándolas;
  - la modificación y la baja bloquean al cliente, así que dos operaciones simultáneas se hacen de a una.

Los correos al cliente (al registrarlo y al darlo de baja) van en el paso 3, con las pantallas (D-432).

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-422 | Plan del módulo en cinco pasos: modelo; lista con búsqueda; alta, modificación y baja con los correos; notificación de promociones; reserva por formulario. |
| D-423 | El teléfono no es único; solo el DNI. Cambia el modelo relacional. |
| D-424 | Nombre y apellido: letras (con tildes, ñ y ü) y espacios, sin los espacios de los extremos. |
| D-425 | DNI y teléfono: solo dígitos del 0 al 9; el DNI no empieza con 0; sin los espacios de los extremos. |
| D-426 | Correo: el validador de Django sin "localhost" y rechazando una dirección IP. |
| D-427 | Largos máximos del modelo relacional, con sus mensajes. |
| D-428 | DNI único, también con la baja; la reactivación no se contempla. En dos altas simultáneas, la segunda recibe el error del DNI repetido (opción a). |
| D-429 | Las operaciones y sus nombres. |
| D-430 | Un cliente dado de baja no se modifica ni se da de baja; la modificación y la baja bloquean al cliente. |
| D-431 | Los mensajes. |
| D-432 | Los correos al cliente van en el paso 3. |
| D-433 | Cómo se prueba. |

**En las respuestas y la revisión, el autor:**
- aprobó el plan en cinco pasos;
- quitó la unicidad del teléfono;
- admitió la ü;
- preguntó por los riesgos del validador de correos de Django y aprobó cerrarlos (sin "localhost" ni dirección IP);
- decidió rechazar el DNI de un cliente dado de baja, sin reactivación;
- dejó los correos para el paso 3;
- aprobó los mensajes;
- decidió quitar también los espacios del DNI y del teléfono y aceptar solo los dígitos del 0 al 9;
- eligió que la segunda de dos altas simultáneas reciba el error del DNI repetido;
- decidió rechazar un DNI que empieza con 0, después de que se le avisara que "1234567" y "01234567" permitían registrar dos veces a la misma persona;
- aprobó la implementación, la migración de la base real y el cierre de los huecos.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan 68 de 69 ejecuciones; CP-849 paso 1 ya pasa (el DNI ya era único en la base). | [Pruebas_FRoja_Clientes_1.md](../pruebas/Pruebas_FRoja_Clientes_1.md) |
| Implementación | Verificada en una copia: suite, `check`, `makemigrations --check` y hooks. Aprobada y aplicada. | — |
| Migración de la base real | Respaldo y `migrate clientes` (0002). | Sección 5 |
| Fase verde | **2104 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_1.md](../pruebas/Pruebas_FVerde_Clientes_1.md) |
| Mutación | **29 de 32 detectados.** U05 es equivalente; R02 (la ü en el nombre) y A08 (el cliente en memoria) muestran huecos. | [Pruebas_Mutacion_Clientes_1.md](../pruebas/Pruebas_Mutacion_Clientes_1.md) |
| Fase roja de los huecos | CP-828 y CP-841 fallan con R02 y A08. | [Pruebas_FRoja_Clientes_2.md](../pruebas/Pruebas_FRoja_Clientes_2.md) |
| Fase verde | **2104 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_2.md](../pruebas/Pruebas_FVerde_Clientes_2.md) |
| Mutación | **31 de 32 detectados.** Sobrevive solo U05, equivalente. | [Pruebas_Mutacion_Clientes_2.md](../pruebas/Pruebas_Mutacion_Clientes_2.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/clientes/models.py` | **Campos:** las reglas con sus mensajes, y el teléfono sin unicidad.<br>**Métodos:** `clean()` (el DNI repetido), `crear`, `modificar`, `reservas_pendientes` y `dar_baja`. |
| `apps/clientes/migrations/0002_reglas_del_cliente.py` (nuevo) | Los validadores y los mensajes. En la base solo quita la unicidad del teléfono. |
| Pruebas (nuevas) | `apps/clientes/tests/__init__.py`, `conftest.py` y `test_models.py` (CP-825 a CP-849). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **2104 pasan, 6 omitidas, ninguna falla.** |
| Migración de la base real | Con la autorización del autor:<br>• control previo: la base tenía aplicada `clientes.0001` y ningún cliente;<br>• respaldo `GamaGestion/respaldos/gamagestion_antes_clientes_reglas_20261107.dump` (`pg_dump`, 37 tablas con datos);<br>• `manage.py migrate clientes`, que aplicó `0002_reglas_del_cliente`.<br>No se modificó ningún dato. |
| Verificación manual | Todavía no hay pantallas de clientes: llegan en los pasos 2 y 3. |

## 6. Para tener en cuenta

- **Modelo relacional:** quitar la unicidad de `telefono_cliente`.
- **CU-109:**
  - agregar que se admite la ü;
  - aclarar el formato del correo;
  - aclarar que el DNI de un cliente dado de baja también cuenta;
  - aclarar que el DNI no empieza con 0.

  Los cambios están anotados en la sección 5 de [PRUEBAS_clientes_modelos.md](../pruebas/PRUEBAS_clientes_modelos.md).
- **Paso 5:** que una reserva que llega al mismo tiempo que la baja no quede asociada al cliente (D-430) se prueba cuando exista el alta de reservas.
- **Siguiente:** el paso 2, la lista de clientes con la búsqueda por nombre o apellido y por DNI (CU-114, CU-115).
