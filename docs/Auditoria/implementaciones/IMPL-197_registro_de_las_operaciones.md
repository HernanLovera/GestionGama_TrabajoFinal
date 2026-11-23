# IMPL-197: cómo se registran las operaciones

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría (registro de las operaciones) y el anuncio común de las operaciones |
| **Tipo de cambio** | Paso 2a del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11/2026): las respuestas 896 a 906; el documento (907); las pruebas, sus nombres y la adaptación de CP-128 a CP-131 (908); la implementación, con la corrección del rechazo, D-1144 corregida y CP-2057 (909); los controles agregados tras la mutación (911, 912). |
| **Decisiones** | D-1136 a D-1144 ([PRUEBAS_auditoria_registro.md](../pruebas/PRUEBAS_auditoria_registro.md)) |
| **Pruebas** | CP-2049 a CP-2057 (`apps/auditoria/tests/test_registro.py`); CP-128 a CP-131 adaptadas (`apps/comun/tests/test_operaciones.py`) |

---

## 1. Qué se resolvió

- **`registrar_log(operacion, usuario=None, anterior=None, posterior=None)`:**
  - guarda el log con el tipo y el módulo de la lista `OPERACIONES` (75 operaciones), la fecha y hora del momento y el usuario (sin usuario, &quot;Sistema&quot;);
  - una operación que no está en la lista da error (&quot;La operación … no está en la lista de auditoría.&quot;).
- **`instancia(objeto)`:** los campos del objeto, sin el número interno; las referencias por su nombre; los importes, las fechas y horas (en la hora local) y los archivos, en su formato exacto.
- **Los datos sensibles nunca se guardan,** tampoco dentro de los renglones: la contraseña del usuario y la del registro, el identificador de Google, las claves de cobro y los códigos de los enlaces. Con valor se guarda &quot;(dato protegido)&quot;; vacíos, nada; y si cambiaron, &quot;(dato cambiado)&quot; en la posterior.
- **`ejecutar_operacion`** guarda la operación y su log en una misma transacción. Las instancias se las indica cada vista (`antes`, `despues`).
  - Si el log falla, la operación se deshace y se anuncia como no realizada.
  - Un rechazo por datos inválidos no deja log y no deshace lo que la operación haya dejado guardado a propósito, como la orden de pago que vence cuando el pago llega fuera de plazo.
- **Desde este paso,** las 42 llamadas a `ejecutar_operacion` (47 de las 75 operaciones) dejan su log, todavía sin instancias: las agregan los pasos 2b a 2f. Las otras 28 operaciones se registran en sus pasos (2b a 2f y el 3, las sesiones).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/servicios.py` | Nuevo: `OPERACIONES`, `registrar_log`, `instancia`; lo interno: `SENSIBLES`, `PROTEGIDO`, `CAMBIADO`, `_valor` y `_proteger`. |
| `apps/comun/operaciones.py` | `ejecutar_operacion` recibe `antes` y `despues` y registra el log en la transacción de la operación. |
| Pruebas | Nuevo: `apps/auditoria/tests/test_registro.py` (13 pruebas). Adaptadas: CP-128 a CP-131 en `apps/comun/tests/test_operaciones.py` (usan la base y, donde la operación se realiza, un usuario real). |
| Documentos | Nuevo: [PRUEBAS_auditoria_registro.md](../pruebas/PRUEBAS_auditoria_registro.md), con D-1136 a D-1144 y CP-2049 a CP-2057. En `Extras/Cambios_pendientes_documentacion3.md`, una fila más en la sección 1.13. |

## 3. Problemas al implementar

- **El rechazo dentro de la transacción.** La primera versión deshacía también lo que una operación dejaba guardado antes de rechazarse. En la copia hizo fallar 16 pruebas: en 15, lo deshecho era el cambio de &quot;otro usuario&quot; que simulan; en CP-752, el vencimiento de una orden de pago fuera de plazo, un defecto real de esa versión. Se corrigió la implementación y D-1144, y se agregó CP-2057; las 16 pasan sin cambios.
- **Un comentario falso.** Un import se había puesto dentro de la función, con un comentario que justificaba un ciclo de imports que no existe. Se verificó y se movió arriba.
- **Los números.** D-1144 decía &quot;43 operaciones&quot; y en los mensajes al autor se dijo &quot;78&quot;; los correctos son 42 llamadas, 47 operaciones y 75 en la lista. Se corrigió el documento (respuesta 912).

## 4. Registros

- [Pruebas_FRoja_Auditoria_2.md](../pruebas/Pruebas_FRoja_Auditoria_2.md): las pruebas nuevas no cargan; el resto pasa. La primera corrida se cortó entera por el error de import de las pruebas nuevas y se repitió sin ellas; el número de pruebas que pasan se escribió antes de tener el resultado y se corrigió (de 37 a 42), lo que se informó al autor después.
- [Pruebas_FVerde_Auditoria_2.md](../pruebas/Pruebas_FVerde_Auditoria_2.md): suite completa, 3938 pasan, 0 fallan y 1 omitida (CP-281, que queda pendiente para después del módulo). Con los controles de la respuesta 912 (2 pruebas más en `test_registro.py`), las de auditoría y `comun` pasan: 55.
- [Pruebas_Mutacion_Auditoria_2.md](../pruebas/Pruebas_Mutacion_Auditoria_2.md): 27 de 27 detectados.

## 5. Pendiente

- **Pasos 2b a 2f:** las instancias de cada operación, con sus objetos afectados, y los logs de las 28 operaciones que no pasan por `ejecutar_operacion`. Al cerrar el paso 2, una prueba que controle que cada una de las 75 operaciones tenga su log verificado.
