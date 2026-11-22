# IMPL-188: los gráficos del informe

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos (gráficos) |
| **Tipo de cambio** | Paso 3 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/11/2026): las respuestas 750 a 758, el documento (760), las pruebas (761), la implementación con sus funciones internas después de ver el PDF de muestra (762), las respuestas 763 y 764, y los pasos de la mutación (765 y 766) |
| **Decisiones** | D-1070 a D-1080 ([PRUEBAS_informes_graficos.md](../pruebas/PRUEBAS_informes_graficos.md)) |
| **Pruebas** | CP-1984 a CP-1993 (`apps/informes/tests/test_graficos.py`) |

---

## 1. Qué se resolvió

- **`graficos_del_informe(datos)`** en `apps/informes/graficos.py` (nuevo). Recibe lo que devuelve `datos_del_informe` (paso 2) y devuelve el SVG de cada gráfico como texto. No usa librerías nuevas; WeasyPrint dibuja el SVG incrustado en el HTML.
- **Informe mensual:** `operaciones`, `ingresos` y `perdidas`, con barras del mes anterior (gris azulado) contra el mes del informe (azul oscuro).
- **Informe por período:** `operaciones` y `perdidas` en barras por mes, y `facturacion` en dos líneas con un punto por mes.
- **El anillo de categorías** (`categorias`), en los dos informes: hasta seis porciones; con más, las cinco primeras y "Otras" en gris. Sin ventas exitosas no hay anillo.
- **Los números**, como en los modelos: "$ 13,23 M", "$ 72.900", "61 mil", "$ 400", "−$ 2.884". La escala va a intervalos redondos y baja hasta los negativos, que quedan debajo de la línea del 0.
- **Lo que se ajustó al ver el PDF de muestra:** los dos gráficos chicos del mensual tienen menos margen, barras más anchas y números más chicos, y un nombre de grupo que no entra va en dos renglones.
- **Los textos se escapan** con `html.escape`: un nombre con "&" o "<" no rompe el SVG. El de `xml.sax.saxutils` hace lo mismo, pero el hook bandit lo rechaza (B406).
- **El informe a pedido de 2 a 12 meses** (D-1079) se controla en el formulario del paso 6.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/graficos.py` | Nuevo: `graficos_del_informe` y sus funciones internas. |
| Pruebas | Nuevo: `apps/informes/tests/test_graficos.py`, que usa los ayudantes de `test_calculo.py` para la prueba de integración. |
| Documentos | Nuevo: [PRUEBAS_informes_graficos.md](../pruebas/PRUEBAS_informes_graficos.md), con D-1070 a D-1080 y CP-1984 a CP-1993. En `Extras/Cambios_pendientes_documentacion3.md`, la fila del CU-55 ahora dice "de dos a doce meses". |

## 3. Registros

- [Pruebas_FRoja_Informes_3.md](../pruebas/Pruebas_FRoja_Informes_3.md): las 10 pruebas no cargan (no existe `graficos.py`).
- [Pruebas_FVerde_Informes_3.md](../pruebas/Pruebas_FVerde_Informes_3.md): suite completa, 3853 pasan, 0 fallan y 1 omitida (CP-281). Después, los pasos de la mutación.
- [Pruebas_Mutacion_Informes_3.md](../pruebas/Pruebas_Mutacion_Informes_3.md): 47 de 50 detectados. N08, E02 y E03 quedan sin cubrir por decisión del autor.

## 4. Pendiente

- **Paso 4:** la plantilla y el PDF, que ponen cada gráfico en su sección.
- **Paso 6:** el formulario del informe a pedido, de 2 a 12 meses.
- **Pregunta 759**, sin decidir: el autor avisará si se agrega un `poblar_ventas` como paso nuevo entre el 4 y el 5.
