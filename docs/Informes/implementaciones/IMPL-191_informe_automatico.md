# IMPL-191: el informe mensual automático

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos (informe automático) |
| **Tipo de cambio** | Paso 5 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/11/2026): las respuestas 798 a 805, el documento (806), las pruebas con la corrección del único gerente (807), la implementación con sus funciones internas y el permiso para probarla en la base real (808), y la mutación (809). La entrada de `config/settings/base.py` la agregó el autor. |
| **Decisiones** | D-1100 a D-1105 ([PRUEBAS_informes_automatico.md](../pruebas/PRUEBAS_informes_automatico.md)) |
| **Pruebas** | CP-2011 a CP-2017 (`apps/informes/tests/test_automatico.py`) |

---

## 1. Qué se resolvió

- **La tarea `generar_informe_mensual`** corre todas las noches a las 00:10. Si el último mes cerrado no tiene su informe automático, lo genera (sin usuario); si ya lo tiene, no hace nada. Así el día 1 genera el del mes que terminó y, si el servidor estuvo apagado, lo genera la primera noche en que vuelve a correr. Un solo automático por mes; los manuales no cuentan. Un mes sin operaciones se genera igual.
- **El correo al gerente** (hay uno solo, siempre activo) lleva el asunto "Informe mensual de ventas — Octubre 2026", el cuerpo con el código y el período, y el PDF adjunto ("INF-00000001.pdf").
- **Los avisos del sistema**, solo para el gerente:
  - "Informe mensual generado";
  - "Informe mensual sin enviar", si falla el correo: el informe queda guardado y no se vuelve a enviar;
  - "Informe mensual no generado", si falla la generación: no queda nada y se vuelve a intentar la noche siguiente.

  Hasta que exista el módulo de notificaciones, estos avisos no se ven en ninguna pantalla.
- **La programación:** la entrada "generar-informe-mensual" en `CELERY_BEAT_SCHEDULE`. Para que corra sola hace falta el worker y el beat de Celery, como en el servidor.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/tasks.py` | Nuevo: `generar_informe_mensual` y sus funciones internas (`_enviar`, `_avisar`). |
| `config/settings/base.py` | La entrada "generar-informe-mensual" en `CELERY_BEAT_SCHEDULE` (agregada por el autor). |
| Pruebas | Nuevo: `apps/informes/tests/test_automatico.py`. |
| Documentos | Nuevo: [PRUEBAS_informes_automatico.md](../pruebas/PRUEBAS_informes_automatico.md), con D-1100 a D-1105 (D-1101 y D-1102 corregidos: un solo gerente) y CP-2011 a CP-2017. En `Extras/Cambios_pendientes_documentacion3.md`, dos filas del CU-54 en la sección 1.12. |

## 3. Registros

- [Pruebas_FRoja_Informes_5.md](../pruebas/Pruebas_FRoja_Informes_5.md): las 7 pruebas no cargan (no existe `tasks.py`).
- [Pruebas_FVerde_Informes_5.md](../pruebas/Pruebas_FVerde_Informes_5.md): suite completa, 3877 pasan, 0 fallan y 1 omitida (CP-281).
- [Pruebas_Mutacion_Informes_5.md](../pruebas/Pruebas_Mutacion_Informes_5.md): 17 de 18 detectados. T01 queda como equivalente.

## 4. Prueba en la base real

Con el permiso del autor (respuesta 808), el 21/11/2026 se corrió la tarea una vez en la base real, sin Celery, desde la consola del proyecto. Generó INF-00000001, automático, de octubre de 2026 (con 63 ventas y 18 reservas; el PDF pesa 347 KB), mandó el correo al gerente y dejó el aviso "Informe mensual generado" con el detalle "INF-00000001 (octubre 2026)".

## 5. Pendiente

- **Paso 6:** generar el informe a pedido (CU-55), con el formulario de 2 a 12 meses.
- **El módulo de notificaciones:** mostrar los avisos del sistema al gerente.
