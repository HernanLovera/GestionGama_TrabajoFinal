# Pruebas — Mutación 13 — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | El admin de los logs y de los reportes (D-1232, D-1233) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_admin.py` (CP-2196 y CP-2197) |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_12.md](Pruebas_Mutacion_Auditoria_12.md) |
| **Implementación** | [IMPL-208](../implementaciones/IMPL-208_admin_de_auditoria.md) |
| **Método** | 13 mutantes en una copia del proyecto igual a él, sobre `apps/auditoria/admin.py`: 3 sobre lo que no se puede hacer (agregar, modificar, borrar), 6 sobre los logs (el orden, los filtros, la búsqueda y el detalle) y 4 sobre los reportes (el archivo, sus logs y la búsqueda). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Base de prueba propia (`mutaud13`). |

---

## 1. Resultado

**12 de 13 detectados y 1 equivalente** (R04).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| A01 | se puede agregar | Detectado (CP-2196, CP-2197) |
| A02 | se puede modificar | Detectado (CP-2196, CP-2197) |
| A03 | se puede borrar | Detectado (CP-2196, CP-2197) |
| L01 | los logs del más viejo al más reciente | Detectado (CP-2196) |
| L02 | sin el filtro por módulo | Detectado (CP-2196) |
| L03 | sin el filtro por usuario | Detectado (CP-2196) |
| L04 | la búsqueda sin el ID | Detectado (CP-2196) |
| L05 | la búsqueda sin la operación | Detectado (CP-2196) |
| L06 | el detalle sin las instancias | Detectado (CP-2196) |
| R01 | el archivo con su enlace | Detectado (CP-2197) |
| R02 | el reporte sin sus logs | Detectado (CP-2197) |
| R03 | la búsqueda de reportes sin el código | Detectado (CP-2197) |
| R04 | los logs del reporte se pueden agregar | Equivalente (respuesta 1076): el reporte no se puede modificar, así que Django muestra su detalle entero de solo lectura, con sus logs, y rechaza cualquier envío; lo que diga el bloque de los logs por su cuenta no cambia nada. Se deja igual la prohibición en el bloque. |
