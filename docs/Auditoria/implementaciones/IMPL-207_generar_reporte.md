# IMPL-207: generar el reporte de auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría (paso 6, hecho después del 7): generar el reporte (CU-60, CO-70) |
| **Tipo de cambio** | Paso 6 del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación, con la de CP-2138 |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1041 a 1048; el documento (1063); las pruebas y sus nombres (1064); la implementación, sus nombres y la corrección de CP-2189 (1065); los mutantes sobrevivientes (1066). |
| **Decisiones** | D-1223 a D-1231 ([PRUEBAS_auditoria_generar_reporte.md](../pruebas/PRUEBAS_auditoria_generar_reporte.md)) |
| **Pruebas** | CP-2184 a CP-2195 (`apps/auditoria/tests/test_generar_reporte.py`); CP-2138, con su tabla completa |

---

## 1. Qué se resolvió

- **El botón &quot;Generar reporte&quot;** de la pestaña de reportes, con la ventana del rango (con el calendario), sus validaciones y la confirmación.
- **La generación en segundo plano**, de a una, con la marca en la caché; el correo con el PDF y la notificación; las fallas del correo y de la generación.
- **El guardado** en una transacción: el código RPA, el PDF, el reporte, sus vínculos con los logs y su log &quot;Reporte de auditoría generado&quot;. Si el rango llega hasta hoy, el reporte incluye los logs hasta ese momento y lo dice.
- **CP-2138 deja de fallar**: las 72 operaciones de la lista tienen su caso; se hizo su mutación, pendiente desde D-1180.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/models.py` | `ReporteAuditoria.generar(desde, hasta, usuario)`. |
| `apps/auditoria/reporte.py` | `html_del_reporte`: &quot;Registros incluidos&quot; hasta la hora de la generación si el rango llega hasta ese día. |
| `apps/auditoria/forms.py` | `PeriodoReporteForm`. |
| `apps/auditoria/tasks.py` | Nuevo: `MARCA_REPORTE` y la tarea `generar_reporte`, con `_enviar` y `_avisar`. |
| `apps/auditoria/views/generar.py`, `views/__init__.py` y `urls.py` | Nuevas: `nuevo_reporte`, `confirmar_reporte`, `volver_reporte` y `aplicar_reporte`, y sus direcciones. |
| Plantillas | Nuevas: `partials/_modal_rango_reporte.html` y `partials/_modal_confirmar_reporte.html`. En `auditoria/reportes.html`, el botón &quot;Generar reporte&quot;. |
| `static/css/auditoria.css` | Los estilos del botón y de las dos ventanas. |
| Pruebas | Nueva: `apps/auditoria/tests/test_generar_reporte.py`. En `test_cobertura.py`, &quot;Reporte de auditoría generado&quot; con su caso (CP-2190). |
| Documentos | Nuevo: [PRUEBAS_auditoria_generar_reporte.md](../pruebas/PRUEBAS_auditoria_generar_reporte.md), con D-1223 a D-1231 y CP-2184 a CP-2195. CP-2138, &quot;Aprobada&quot; en [PRUEBAS_auditoria_informes.md](../pruebas/PRUEBAS_auditoria_informes.md). |

## 3. Problemas al implementar

- **`reporte.logs` son los vínculos**, no los logs: las pruebas comparan `log_id` (se vio antes de correrlas).
- **El orden de las importaciones** de `views/__init__.py` (ruff) y **CP-2189**, que buscaba el log del primer reporte después de generar el segundo; se corrigieron.
- **Un mutante mal apuntado** (V04, a la fecha de inicio en lugar de la de finalización); se corrigió antes de correr.
- **Una falla suelta de CP-2194** en la primera corrida de la mutación, que no se repitió en otras tres corridas.
- **CP-2186 no usaba las fechas ocultas de la confirmación** (T03); se cambió la prueba (1066). Al escribir el cambio, un heredoc convirtió `\b` en un carácter de retroceso; se corrigió con un script.

## 4. Registros

- [Pruebas_FRoja_Auditoria_12.md](../pruebas/Pruebas_FRoja_Auditoria_12.md): las pruebas del paso no cargan; CP-2138 ya pasa.
- [Pruebas_FVerde_Auditoria_12.md](../pruebas/Pruebas_FVerde_Auditoria_12.md): suite completa, 4096 pasan, ninguna falla y 1 omitida (CP-281).
- [Pruebas_Mutacion_Auditoria_12.md](../pruebas/Pruebas_Mutacion_Auditoria_12.md): 29 de 30 detectados y 1 equivalente (G06).

## 5. Pendiente

- **Paso 8:** el admin y la limpieza, con las acciones del admin de todos los módulos (D-1166).
- **Paso 9:** los recorridos completos (se deciden en ese paso, respuesta 1057).
- **Paso 10:** el despliegue (la tarea del reporte, en el worker de Celery).
- **Después del módulo:** CP-281 (`pendiente-cp-281`, en la memoria del asistente).
