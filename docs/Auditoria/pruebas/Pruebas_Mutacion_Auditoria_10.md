# Pruebas — Mutación 10 — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | El contenido y el PDF del reporte de auditoría (D-1205 a D-1213) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_reporte_pdf.py` (CP-2164 a CP-2175) y `apps/proveedores/tests/test_auditoria.py` (con CP-2115, CP-2117 y CP-2119) |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_9.md](Pruebas_Mutacion_Auditoria_9.md) |
| **Implementación** | [IMPL-205](../implementaciones/IMPL-205_reporte_pdf.md) |
| **Método** | 41 mutantes en una copia del proyecto igual a él: 30 sobre `apps/auditoria/reporte.py` (el período y su orden, la identificación, los valores en la línea, el detalle, el encabezado, el pie y el PDF), 9 sobre las plantillas del reporte y 2 sobre el proveedor del catálogo (`apps/proveedores/auditoria.py`). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Base de prueba propia (`mutaud10`). |

---

## 1. Resultado

**41 de 41 detectados.** En la primera corrida, 36 de 40: sobrevivieron I05, L02, D08 y D09. I05 mostró un defecto: un dato de la identificación guardado vacío (null) no se omitía (&quot;Jorge Paz (—)&quot;); se corrigió el código y, con el acuerdo del autor (respuesta 1040), se agregaron los casos a CP-2168 y CP-2173. Se sumó I09, que deshace la corrección. Los cinco se volvieron a correr: detectados.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| P01 | sin el primer día del período | Detectado (CP-2165, CP-2166, CP-2168, CP-2169, CP-2171, CP-2172) |
| P02 | sin el último día del período | Detectado (CP-2165, CP-2166, CP-2172) |
| P03 | a la misma hora, el ID al revés | Detectado (CP-2165) |
| P04 | del más reciente al más antiguo | Detectado (CP-2165) |
| I01 | el producto solo por su código | Detectado (CP-2168, CP-2169, CP-2174) |
| I02 | las personas como cualquier otra instancia | Detectado (CP-2170, CP-2171, CP-2173) |
| I03 | las numeradas sin su fila | Detectado (CP-2169, CP-2173, CP-2174) |
| I04 | las partes separadas por un guion corto | Detectado (CP-2168, CP-2169, CP-2173, CP-2174) |
| I05 | un dato faltante deja su lugar vacío | Detectado (CP-2173); sobrevivió en la primera corrida: se agregó a CP-2173 un enlace sin descuento (respuesta 1040) |
| I06 | el catálogo sin identificación | Detectado (CP-2173) |
| I07 | la respuesta, primero la consulta | Detectado (CP-2173) |
| I08 | el enlace sin identificación | Detectado (CP-2173) |
| I09 | un dato vacío de la identificación se muestra | Detectado (CP-2173); agregado después de la primera corrida, con la corrección del código (respuesta 1040) |
| L01 | los valores sueltos separados por barras | Detectado (CP-2171) |
| L02 | la lista vacía sin guion | Detectado (CP-2173); sobrevivió en la primera corrida: se agregaron a CP-2173 los permisos vacíos de un rol (respuesta 1040) |
| D01 | también lo que no cambió | Detectado (CP-2168, CP-2169, CP-2171, CP-2172, CP-2174) |
| D02 | la identificación repetida en un alta | Detectado (CP-2169, CP-2170) |
| D03 | los datos protegidos en un alta | Detectado (CP-2169, CP-2170) |
| D04 | las listas de un alta en la línea | Detectado (CP-2169, CP-2174) |
| D05 | las listas que cambiaron en la línea | Detectado (CP-2169, CP-2171) |
| D06 | el cambio con otra flecha | Detectado (CP-2168, CP-2169, CP-2171, CP-2172, CP-2174) |
| D07 | las instancias en el orden de Antes | Detectado (CP-2169, CP-2171, CP-2174) |
| D08 | la identificación que cambió no se muestra como cambio | Detectado (CP-2168); sobrevivió en la primera corrida: se agregó a CP-2168 un producto renombrado (respuesta 1040) |
| D09 | un alta toma los datos de Antes | Detectado (CP-2168); sobrevivió en la primera corrida: lo detecta el producto renombrado de CP-2168 (respuesta 1040) |
| H01 | el pie sin Solicitud manual | Detectado (CP-2164) |
| H02 | el pie sin la hora | Detectado (CP-2164) |
| H03 | los registros incluidos sin los segundos | Detectado (CP-2165) |
| H04 | siempre en plural | Detectado (CP-2166) |
| H05 | el período con el año corto | Detectado (CP-2164, CP-2166) |
| X01 | el PDF es el HTML | Detectado (CP-2175) |
| T01 | un log sin instancias, sin su texto | Detectado (CP-2167) |
| T02 | sin logs, sin el aviso | Detectado (CP-2166) |
| T03 | la hora sin los segundos | Detectado (CP-2165) |
| T04 | los datos separados por comas | Detectado (CP-2168, CP-2169, CP-2170, CP-2171, CP-2172) |
| T05 | la lista que cambió sin la de antes | Detectado (CP-2171) |
| T06 | sin el número de página | Detectado (CP-2164) |
| T07 | el título sin el código | Detectado (CP-2164) |
| T08 | la nota sin la segunda oración | Detectado (CP-2165) |
| T09 | la tabla chica sin encabezados | Detectado (CP-2169, CP-2171, CP-2174) |
| C01 | el catálogo de después sin el proveedor | Detectado (CP-2115, CP-2117, CP-2119) |
| C02 | el catálogo de antes sin el proveedor | Detectado (CP-2117, CP-2119) |
