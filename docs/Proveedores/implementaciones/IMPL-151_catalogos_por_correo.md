# IMPL-151: Los catálogos que llegan por correo (paso 5)

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (revisión de la casilla de los catálogos; tarea; comando) |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en el proyecto y en una copia), implementación (fase verde), verificación por mutación y pruebas agregadas por la mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): las decisiones D-847 a D-857 (la revisión cada 5 minutos con una tarea de Celery, la configuración en el `.env`, el remitente, los adjuntos, las fallas, el bloqueo, el aviso de una falla inesperada, el módulo aparte y el comando), las pruebas, la implementación y las pruebas agregadas por la mutación |
| **Decisiones** | D-847 a D-857 (en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)) |
| **Pruebas** | CP-1519 a CP-1534 |
| **Documentación** | CU-27; RF-08; RNF-12 |
| **Registros** | [Fase roja 10](../pruebas/Pruebas_FRoja_Proveedores_10.md), [fase roja 11](../pruebas/Pruebas_FRoja_Proveedores_11.md), [fase verde 7](../pruebas/Pruebas_FVerde_Proveedores_7.md), [mutación 6](../pruebas/Pruebas_Mutacion_Proveedores_6.md) |

---

## 1. Qué se resolvió

- **La revisión de la casilla** (CU-27 paso 1): cada 5 minutos, una tarea de Celery entra por IMAP a la casilla de los catálogos y toma los correos no leídos de la bandeja de entrada, en el orden en que llegaron; cada uno se marca como leído al tomarlo. Sin la casilla configurada, no hace nada.
- **Qué correos son catálogos:** el proveedor se reconoce por el remitente (sin distinguir mayúsculas); los de otros remitentes, de proveedores dados de baja y los que no traen un .xlsx o .csv se ignoran. Con un catálogo, se procesa como el de la ventana (paso 4), sin usuario; con más de uno, se rechaza.
- **Los avisos:** un catálogo rechazado o una falla inesperada al procesarlo se avisan al gerente por el sistema y por correo (D-842); una falla de conexión queda en el log y se reintenta en la revisión siguiente.
- **El bloqueo:** dos revisiones no corren a la vez (una llave propia en el caché, que vence a los 30 minutos); no frena a las demás tareas.
- **El comando** `python manage.py revisar_catalogos`, para revisar la casilla a mano.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/buzon.py` (nuevo) | `revisar_catalogos` (con el bloqueo), `revisar_la_casilla` (la conexión IMAP), `procesar_correo` (el remitente, el catálogo y los avisos) y `adjuntos_del_correo`. |
| `apps/proveedores/tasks.py` | La tarea `revisar_catalogos_por_correo`. |
| `apps/proveedores/management/commands/revisar_catalogos.py` (nuevo, con los `__init__.py`) | El comando. |
| `config/settings/base.py` (lo editó el autor) | `CATALOGOS_IMAP_HOST`, `CATALOGOS_IMAP_PUERTO`, `CATALOGOS_IMAP_USUARIO` y `CATALOGOS_IMAP_CONTRASENA` (del `.env`) y la tarea `revisar-catalogos-por-correo`, cada 5 minutos. Black quitó una línea en blanco. |
| Pruebas | `apps/proveedores/tests/test_buzon.py` (nuevo), con la casilla simulada. |
| Documentos | `PRUEBAS_proveedores_modelos.md` (D-847 a D-857, CP-1519 a CP-1534, la trazabilidad y el cambio al TF), los registros, este IMPL y, fuera del proyecto, `Cambios_pendientes_documentacion3.md` (sección 1.7) y `Guia_de_despliegue.md`. |

## 3. Problemas y errores

- **Recibir el correo en el momento:** el sistema no es el servidor de correo, así que tiene que preguntar. El autor eligió revisar cada 5 minutos con Celery, en lugar del aviso inmediato de IMAP IDLE (un proceso más corriendo siempre) o del aviso de Gmail (sin localhost y atado a Gmail).
- **Un ciclo de importación:** `buzon.py` usa el aviso del rechazo de `tasks.py`, y la tarea usa `buzon.py`: la tarea lo importa adentro de la función.
- **La mutación** dejó 5 sobrevivientes; el autor aprobó las pruebas de D-857, que los detectan.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 10 (en el proyecto) | `test_buzon.py` no carga: falta `apps.proveedores.buzon`. |
| Fase roja 11 (en una copia, con las piezas vacías) | 16 de 18 fallan por su regla; las 2 que pasan son de &quot;no ocurre&quot;. |
| Fase verde 7: suite completa (en el proyecto) | **3124 pasan, 4 fallan (CP-1443, CP-1444, CP-1148 y CP-1149, esperado), 6 omitidas.** |
| Fase verde 7: proveedores, con los pasos de D-857 | 318 pasan, 2 fallan (CP-1443 y CP-1444, esperado). |
| Mutación 6 | 34 de 34 detectados (5 con las pruebas de D-857). Los 16 casos con un mutante propio. |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Pautas de seguridad | La contraseña de la casilla está solo en el `.env`; la conexión es cifrada (IMAP con SSL); el remitente solo identifica al proveedor (un correo falso de un proveedor pasa por las mismas validaciones del archivo que el de la ventana, y solo cambia su catálogo interno, nunca el inventario); los archivos se guardan con el mismo control del paso 4. |

## 5. Pendiente

- El autor: configurar la casilla en el `.env` de su PC para probarlo (con Celery beat y el worker, o con `python manage.py revisar_catalogos`).
- Al desplegar: las mismas cuatro líneas en el `.env` del servidor y reiniciar `gama-celery` y `gama-beat` (en la guía de despliegue).
- Paso 6: ver y descargar el catálogo (CU-36).

## 6. Posible mejora (no se implementa)

El proveedor se reconoce solo por el remitente, que se puede falsificar: alguien podría mandar un correo haciéndose pasar por un proveedor y cambiar su catálogo interno (no el inventario: el precio de compra cambia solo con CU-40). Se cubriría aceptando solo los correos que el servidor de la casilla marca como auténticos (SPF y DKIM, en el encabezado `Authentication-Results`). Decisión del autor (14/11/2026): queda anotado como posible mejora y no se implementa, por ser un proyecto académico.
