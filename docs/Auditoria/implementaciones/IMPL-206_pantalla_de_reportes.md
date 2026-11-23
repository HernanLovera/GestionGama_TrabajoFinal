# IMPL-206: la pantalla de los reportes de auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría (paso 7, hecho antes que el 6): la pantalla de los reportes (CU-61, CU-62, CU-68 y CU-69) |
| **Tipo de cambio** | Paso 7 del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): hacer el paso 7 antes que el 6 (1041 a); las respuestas 1049 a 1058; el documento y la fila de CU-68 en `Cambios_pendientes` (1059); las pruebas y sus nombres (1060); la implementación y sus nombres (1061); el aviso del reporte que no existe (1062). |
| **Decisiones** | D-1214 a D-1222 ([PRUEBAS_auditoria_pantalla_reportes.md](../pruebas/PRUEBAS_auditoria_pantalla_reportes.md)) |
| **Pruebas** | CP-2176 a CP-2183 (`apps/auditoria/tests/test_vistas_reportes.py`) |

---

## 1. Qué se resolvió

- **La pestaña &quot;Reportes&quot;**, en `/auditoria/reportes/`, solo para el gerente, como la pantalla de informes: la lista (código, período, fecha y hora de creación, quién lo pidió y &quot;Ver&quot;), del más reciente al más viejo, 15 por página, con la búsqueda por código y el filtro por día de creación.
- **La ventana de cada reporte**, con el PDF en el visor del navegador y &quot;Descargar&quot;; el aviso del archivo que no está y el del reporte que no existe.
- **Las pestañas**: &quot;Reportes&quot;, en la pantalla de logs, ahora lleva a esta pestaña; &quot;Logs&quot;, de vuelta a la de logs.
- **Pendiente del paso 6:** el botón &quot;Generar reporte&quot;.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/forms.py` | `FiltroReportesForm`, con `filtros()` y `filtrar()`. |
| `apps/auditoria/views/reportes.py` | Nuevo: `reportes`, `ver_reporte`, `pdf_reporte` y `descargar_reporte`, con `entregar_pdf` y `tiene_archivo`. |
| `apps/auditoria/views/__init__.py` y `apps/auditoria/urls.py` | Las vistas y las direcciones `auditoria:reportes`, `auditoria:ver_reporte`, `auditoria:pdf_reporte` y `auditoria:descargar_reporte`. |
| Plantillas | Nuevas: `auditoria/reportes.html`, `partials/_tabla_reportes.html` y `partials/_modal_reporte.html`. En `auditoria/logs.html`, la pestaña &quot;Reportes&quot; con su enlace. |
| `static/css/auditoria.css` | Sin los estilos de la pestaña deshabilitada; con los de la ventana del reporte. |
| Pruebas | Nueva: `apps/auditoria/tests/test_vistas_reportes.py` (8 pruebas). |
| Documentos | Nuevo: [PRUEBAS_auditoria_pantalla_reportes.md](../pruebas/PRUEBAS_auditoria_pantalla_reportes.md), con D-1214 a D-1222 y CP-2176 a CP-2183. En `Extras/Cambios_pendientes_documentacion3.md`, la fila de CU-68. |

## 3. Problemas al implementar

- **La migración del paso 4 difería entre la copia y el proyecto**, solo en el formato (el hook black la reformatea en el proyecto); se igualó la copia.
- **La mutación se lanzó sin aviso de fin** (desde el shell, no como tarea); se revisó su resultado al terminar la fase verde.
- **Un aviso sin decisión ni caso** (&quot;El reporte no existe.&quot;, tomado de informes): lo mostró la mutación (V08); se agregó a D-1218 y a CP-2181 (1062).

## 4. Registros

- [Pruebas_FRoja_Auditoria_11.md](../pruebas/Pruebas_FRoja_Auditoria_11.md): 8 fallan, como se esperaba.
- [Pruebas_FVerde_Auditoria_11.md](../pruebas/Pruebas_FVerde_Auditoria_11.md): suite completa, 4074 pasan, 1 falla esperada (CP-2138) y 1 omitida (CP-281).
- [Pruebas_Mutacion_Auditoria_11.md](../pruebas/Pruebas_Mutacion_Auditoria_11.md): 28 de 28 detectados.

## 5. Pendiente

- **Paso 6:** generar el reporte (CU-60), con el botón &quot;Generar reporte&quot; en esta pestaña (respuestas 1041 a 1048), su log y su caso en la tabla de CP-2138, y la mutación de CP-2138.
- **Paso 8:** las acciones del admin de todos los módulos (D-1166).
- **Paso 9:** los recorridos completos (se deciden en ese paso, respuesta 1057).
