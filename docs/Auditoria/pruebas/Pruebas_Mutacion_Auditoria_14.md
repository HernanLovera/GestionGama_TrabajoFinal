# Pruebas — Mutación 14 — Auditoría

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Alcance** | Los datos sueltos de una instancia, en la ventana del log y en el reporte (D-1282). D-1281 (la pantalla de carga) es JavaScript, sin prueba automática. |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_vistas_logs.py` y `test_reporte_pdf.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_13.md](Pruebas_Mutacion_Auditoria_13.md) |
| **Implementación** | [IMPL-217](../implementaciones/IMPL-217_datos_sueltos_y_pantalla_de_carga.md) |
| **Método** | 8 mutantes en una copia del proyecto igual a él: 5 sobre `apps/auditoria/presentacion.py` y 3 sobre `apps/auditoria/reporte.py`. Cada uno cambia una regla, se corren las pruebas de la pantalla de logs y del reporte, y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**8 de 8 detectados.**

| Mutante | Qué cambia | Resultado |
|---|---|---|
| P01 | un dato suelto se trata como un objeto | Detectado (CP-2172, CP-2246, CP-2247) |
| P02 | la ventana sin el bloque de los datos sueltos | Detectado (CP-2246) |
| P03 | otro rótulo para el bloque | Detectado (CP-2172, CP-2246, CP-2247) |
| P04 | el dato suelto sin valor antes muestra el de después | Detectado (CP-2246) |
| P05 | el dato suelto siempre resaltado | Detectado (CP-2246) |
| R01 | el reporte sin el bloque de los datos sueltos | Detectado (CP-2172, CP-2247) |
| R02 | el reporte muestra &quot;antes → después&quot; aunque el dato esté de un solo lado | Detectado (CP-2172, CP-2247) |
| R03 | el reporte toma el valor de antes en lugar del de después | Detectado (CP-2172, CP-2247) |

## 2. Sobrevivientes

Ninguno.
