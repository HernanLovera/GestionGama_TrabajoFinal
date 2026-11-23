# Pruebas — Mutación 12 — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | Generar el reporte (D-1223 a D-1231) y la prueba de cierre CP-2138 (D-1180) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_generar_reporte.py` (CP-2184 a CP-2195) y `apps/auditoria/tests/test_cobertura.py` (CP-2138) |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_11.md](Pruebas_Mutacion_Auditoria_11.md) |
| **Implementación** | [IMPL-207](../implementaciones/IMPL-207_generar_reporte.md) |
| **Método** | 30 mutantes en una copia del proyecto igual a él: 7 sobre el guardado y su log (`ReporteAuditoria.generar`), 2 sobre el rango hasta hoy (`html_del_reporte`), 4 sobre las validaciones (`PeriodoReporteForm`), 4 sobre las vistas, 6 sobre la tarea, 4 sobre las plantillas y los 3 de CP-2138 pendientes desde D-1180 (una operación nueva sin su caso, una operación de la tabla que ya no está en la lista y un caso de la tabla que no está en ninguna prueba). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Base de prueba propia (`mutaud12`). |

---

## 1. Resultado

**29 de 30 detectados y 1 equivalente.** C01 a C03 los detecta CP-2138 (el corredor no reconoce las pruebas fuera de una clase: aparecían sin caso). T03 mostró que CP-2186 no usaba las fechas ocultas de la confirmación; se cambió la prueba y se volvió a correr: detectado.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| G01 | otro prefijo del código | Detectado (CP-2189, CP-2190, CP-2191, CP-2193, CP-2194) |
| G02 | sin los vínculos con los logs | Detectado (CP-2189, CP-2190, CP-2191) |
| G03 | sin su log | Detectado (CP-2189, CP-2190, CP-2191) |
| G04 | el log como del sistema | Detectado (CP-2190) |
| G05 | si falla, queda el archivo | Detectado (CP-2191) |
| G06 | el log del reporte entra en su propio reporte | Equivalente (respuesta 1066): las dos lecturas de los logs pasan antes de registrar el log del reporte, en la misma transacción: traen los mismos logs. |
| G07 | fuera de una transacción | Detectado (CP-2191) |
| R01 | hasta hoy, sin la hora | Detectado (CP-2192) |
| R02 | siempre con la hora | Detectado (CP-2192) |
| V01 | el inicio después del fin se acepta | Detectado (CP-2185) |
| V02 | hoy no se puede elegir | Detectado (CP-2185) |
| V03 | las fechas futuras se aceptan | Detectado (CP-2185) |
| V04 | las fechas en otro formato | Detectado (CP-2185) |
| W01 | sin la marca, dos a la vez | Detectado (CP-2187, CP-2188) |
| W02 | la marca no vence | Detectado (CP-2188) |
| W03 | la generación sin el gerente | Detectado (CP-2187) |
| W04 | confirmar no vuelve a la pestaña | Detectado (CP-2187, CP-2188) |
| K01 | la marca queda puesta | Detectado (CP-2193, CP-2194, CP-2195) |
| K02 | el correo sin el PDF | Detectado (CP-2193) |
| K03 | la falla de la generación sin correo | Detectado (CP-2195) |
| K04 | la falla del correo, como generado | Detectado (CP-2194) |
| K05 | la notificación para todos | Detectado (CP-2193, CP-2194, CP-2195) |
| K06 | el correo sin quién lo pidió | Detectado (CP-2193) |
| T01 | las fechas como texto | Detectado (CP-2184) |
| T02 | la ventana no conserva lo elegido | Detectado (CP-2185, CP-2186) |
| T03 | la confirmación pierde las fechas al volver | Detectado (CP-2186); en la primera corrida lo marcó una falla de CP-2194 que no se repitió (en otras tres corridas, sin mutantes, pasaron las 21 pruebas); vuelto a correr, sobrevivía: se cambió CP-2186 para usar las fechas ocultas de la confirmación (respuesta 1066) |
| T04 | la pestaña sin el botón | Detectado (CP-2184, CP-2189, CP-2190, CP-2193) |
| C01 | una operación nueva sin su caso | Detectado (CP-2138) |
| C02 | una operación de la tabla que ya no está en la lista | Detectado (CP-2138) |
| C03 | un caso de la tabla que no está en ninguna prueba | Detectado (CP-2138) |
