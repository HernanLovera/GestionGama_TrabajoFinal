# IMPL-095: la carga de lotes por fecha

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos (modelo y base: la carga de lotes y los lotes) |
| **Tipo de cambio** | Corrección previa al paso 10b de ventas: decisiones, pruebas nuevas y ajustadas, fases rojas, implementación (fases verdes), migración de la base y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07/11/2026): la propuesta (es suya), las decisiones, las pruebas, la implementación, el ajuste de CP-603, el cierre del hueco de la mutación 24 y la migración de la base real |
| **Decisiones** | D-410 a D-412 (en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)); modifican D-160 |
| **Pruebas** | CP-805 a CP-809 (sección 27, nuevos); CP-314 (título) y CP-603 (paso 2) ajustados |
| **Documentación** | CU-91 (paso 3); CO-106 y su DSD; CU-126 (el motivo del cambio) |

---

## 1. Qué se resolvió

**El problema.** Al confirmar la carga de lotes (CU-91), el sistema borraba todos los lotes del descuento y los creaba de nuevo con la lista de la pantalla. Un lote que el usuario no tocó quedaba como otro registro, aunque tuviera la misma cantidad y la misma fecha. Hasta ahora no importaba, porque nada dependía de un lote en particular. Pero la cancelación automática de reservas (CU-126) necesita saber si se eliminó "el lote que originó el descuento", y con el borrado completo cualquier modificación de lotes parecía una eliminación.

**La solución** (propuesta del autor). La carga compara cada fecha de la lista con los lotes guardados:
- **misma fecha y misma cantidad:** el lote no se toca;
- **misma fecha y otra cantidad:** se actualiza la cantidad;
- **una fecha guardada que ya no está en la lista:** se elimina ese lote;
- **una fecha nueva:** se crea un lote.

Así, un lote que no cambia sigue siendo el mismo.

**Lo que se conserva de antes:**
- todo se hace en una sola transacción, con el producto bloqueado (D-340);
- se validan todos los lotes de la lista, también los que no cambian (un lote vencido que todavía no se eliminó rechaza la carga);
- el total tiene que ser el stock;
- si algo falla, no cambia ningún lote.

**La fecha identifica al lote dentro de su descuento:**
- un descuento no puede tener dos lotes con la misma fecha, y la base lo impide con una restricción nueva;
- si la lista que se confirma tiene dos lotes con la misma fecha, la carga se rechaza: sumarlos le corresponde a la pantalla, que ya lo hacía.

La pantalla de los lotes no cambia.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-410 | Un descuento no tiene dos lotes con la misma fecha de vencimiento: la base lo impide; dos descuentos distintos sí pueden. Cambia el modelo relacional. |
| D-411 | La carga compara por fecha y conserva los lotes que no cambian, con los mismos controles de antes y todo o nada. Devuelve los lotes como quedaron. Modifica D-160. |
| D-412 | Una lista con fechas repetidas se rechaza con el error general Hay dos lotes con la misma fecha de vencimiento. (opción b, elegida por el autor). |

**En las respuestas y la revisión, el autor:**
- propuso comparar por fecha en lugar de borrar y crear;
- estuvo de acuerdo con:
  - que todo siga siendo todo o nada;
  - validar todos los lotes de la lista final;
  - que cambiar la fecha de un lote equivalga a eliminarlo y crear otro;
  - recalcular el estado;
- aclaró que bajar la cantidad de un lote no cancela una reserva automáticamente, pero que la confirmación de la reserva tiene que dar error si no hay suficientes unidades (se define en el paso de la confirmación);
- eligió rechazar las fechas repetidas en el modelo (opción b) en lugar de sumarlas;
- confirmó que el cambio no viola las pautas de seguridad, y que los dos incumplimientos ya conocidos de la pantalla de los lotes (`quitar_lote` lee `request.POST`; `aplicar_lotes` controla en la vista lo que falta cargar) quedan para la corrección general acordada;
- aprobó ajustar el paso 2 de CP-603 y que CP-805 verifique lo que devuelve la carga.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan CP-805, CP-806 (2) y CP-807; CP-808 y CP-809 ya pasan, porque verifican lo que la carga tenía que conservar. | [Pruebas_FRoja_Descuentos_25.md](../pruebas/Pruebas_FRoja_Descuentos_25.md) |
| Implementación | Verificada en una copia: suite, `check`, `makemigrations --check` y hooks. La suite mostró que el paso 2 de CP-603 pedía dos lotes con la misma fecha: se ajustó, con aprobación. Aprobada y aplicada. | — |
| Migración de la base real | Control previo (sin fechas repetidas), respaldo y `migrate descuentos` (0005). | Sección 5 |
| Fase verde | **1980 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Descuentos_24.md](../pruebas/Pruebas_FVerde_Descuentos_24.md) |
| Mutación | **12 de 14 detectados.** L11 es equivalente; L12 (lo que devuelve la carga) muestra un hueco. | [Pruebas_Mutacion_Descuentos_24.md](../pruebas/Pruebas_Mutacion_Descuentos_24.md) |
| Fase roja del hueco | CP-805 falla con L12. | [Pruebas_FRoja_Descuentos_26.md](../pruebas/Pruebas_FRoja_Descuentos_26.md) |
| Fase verde | **1980 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Descuentos_25.md](../pruebas/Pruebas_FVerde_Descuentos_25.md) |
| Mutación | **13 de 14 detectados.** Sobrevive solo L11, equivalente. | [Pruebas_Mutacion_Descuentos_25.md](../pruebas/Pruebas_Mutacion_Descuentos_25.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/models.py` | `DescPorExpiracion.asociar_lotes`: rechaza las fechas repetidas y compara por fecha con los lotes guardados (no toca, actualiza, elimina o crea); devuelve los lotes como quedaron. `Lote`: la restricción `lote_fecha_unica_por_descuento`. |
| `apps/descuentos/migrations/0005_lote_fecha_unica.py` (nuevo) | La restricción en la base. |
| Pruebas | `apps/descuentos/tests/test_models.py`: la clase `TestCargaDeLotesPorFecha` (CP-805 a CP-809) y el nombre de la prueba de CP-314; `apps/descuentos/tests/test_servicios.py`: el paso 2 de CP-603. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **1980 pasan, 6 omitidas, ninguna falla.** |
| Migración de la base real | Con la autorización del autor:<br>• control previo: 7 lotes, ningún descuento con dos lotes de la misma fecha;<br>• respaldo `GamaGestion/respaldos/gamagestion_antes_lote_fecha_unica_20261107.dump` (`pg_dump`, 37 tablas con datos);<br>• `manage.py migrate descuentos`, que aplicó `0005_lote_fecha_unica`.<br>No se modificó ningún dato. |
| Verificación manual | A cargo del autor: modificar los lotes de un descuento (agregar, quitar y cambiar la cantidad de uno) y confirmar; la pantalla tiene que mostrar la lista confirmada, como antes. |

## 6. Para tener en cuenta

- **Modelo relacional:** queda pendiente agregar la unicidad de `id_descuento` y `fecha_expiracion` en `Lote` (anotado en la sección 5 de [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)).
- **CU-126:** la carga ya sabe qué lotes elimina. Avisar a ventas para cancelar las reservas que dependían de esos lotes se decide y se implementa en el paso de la cancelación automática.
- **Corrección pendiente, decidida por el autor:** los dos incumplimientos de la pantalla de los lotes, junto con el resto de la corrección general antes de cerrar el módulo de ventas.
- **Siguiente:** retomar el paso 10b de ventas con las preguntas guardadas (CU-80 y CU-126).
