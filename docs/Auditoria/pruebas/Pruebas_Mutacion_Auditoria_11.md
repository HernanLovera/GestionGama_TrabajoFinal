# Pruebas — Mutación 11 — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | La pantalla de los reportes (D-1214 a D-1222) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_vistas_reportes.py` (CP-2176 a CP-2183) |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_10.md](Pruebas_Mutacion_Auditoria_10.md) |
| **Implementación** | [IMPL-206](../implementaciones/IMPL-206_pantalla_de_reportes.md) |
| **Método** | 28 mutantes en una copia del proyecto igual a él: 14 sobre las vistas (`apps/auditoria/views/reportes.py`), 3 sobre el filtro (`FiltroReportesForm`) y 11 sobre las plantillas de la pestaña y la pestaña &quot;Reportes&quot; de los logs. Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Base de prueba propia (`mutaud11`). |

---

## 1. Resultado

**28 de 28 detectados.** En la primera corrida, 27 de 28: sobrevivió V08, el aviso &quot;El reporte no existe.&quot;, que venía de la pantalla de informes sin decisión ni caso. Con el acuerdo del autor (respuesta 1062), se agregó a D-1218 y a CP-2181, y se volvió a correr: detectado.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| V01 | la pestaña para cualquiera | Detectado (CP-2176) |
| V02 | la ventana para cualquiera | Detectado (CP-2176) |
| V03 | el PDF y la descarga para cualquiera | Detectado (CP-2176) |
| V04 | 16 reportes por página | Detectado (CP-2178) |
| V05 | del más viejo al más reciente | Detectado (CP-2177, CP-2178, CP-2182, CP-2183) |
| V06 | siempre dice que hay reportes | Detectado (CP-2178) |
| V07 | las páginas sin los filtros | Detectado (CP-2178) |
| V08 | el reporte que no existe sin su aviso | Detectado (CP-2181); sobrevivió en la primera corrida: se agregó a D-1218 el aviso del reporte que no existe y su paso a CP-2181 (respuesta 1062) |
| V09 | sin controlar que esté el archivo | Detectado (CP-2181) |
| V10 | el archivo que no está, sin su aviso | Detectado (CP-2181) |
| V11 | la descarga con otro nombre | Detectado (CP-2180) |
| V12 | el PDF y la descarga al revés | Detectado (CP-2179, CP-2180) |
| V13 | el PDF no se puede mostrar en la página | Detectado (CP-2179) |
| V14 | la ventana siempre con el archivo | Detectado (CP-2181) |
| F01 | la búsqueda distingue mayúsculas | Detectado (CP-2183) |
| F02 | la búsqueda por el comienzo del código | Detectado (CP-2183) |
| F03 | la fecha no restringe | Detectado (CP-2182, CP-2183) |
| T01 | la hora con los segundos | Detectado (CP-2177) |
| T02 | el período sin el fin | Detectado (CP-2177) |
| T03 | sin quién lo generó | Detectado (CP-2177) |
| T04 | el contador no se actualiza al filtrar | Detectado (CP-2182) |
| T05 | sin el texto para el navegador que no muestra el PDF | Detectado (CP-2179) |
| T06 | sin el aviso de la descarga | Detectado (CP-2179) |
| T07 | la pestaña Reportes de los logs sin llevar a ningún lado | Detectado (CP-2177) |
| T08 | la pestaña Logs lleva a los reportes | Detectado (CP-2177) |
| T09 | la búsqueda con otro texto de ayuda | Detectado (CP-2183) |
| T10 | la búsqueda con otra pausa | Detectado (CP-2183) |
| T11 | sin reportes dice que no se encontraron | Detectado (CP-2178) |
