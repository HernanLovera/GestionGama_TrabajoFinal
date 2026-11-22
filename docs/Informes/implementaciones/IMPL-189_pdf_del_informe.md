# IMPL-189: el PDF del informe y su registro

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos (PDF y registro del informe) |
| **Tipo de cambio** | Paso 4 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/11/2026): las respuestas 767 a 775, el documento (776), las pruebas (777), la implementación con sus funciones internas y la corrección de D-1086 después de ver los PDF de muestra (778), y las comprobaciones de la mutación (779 y 780) |
| **Decisiones** | D-1081 a D-1089 ([PRUEBAS_informes_pdf.md](../pruebas/PRUEBAS_informes_pdf.md)) |
| **Pruebas** | CP-1994 a CP-2002 (`apps/informes/tests/test_pdf.py`) |

---

## 1. Qué se resolvió

- **`InformeVenta.generar(desde, hasta, usuario=None)`:** calcula los datos y los gráficos y, en una transacción:
  1. toma el código siguiente (INF-00000001…);
  2. arma el HTML y el PDF;
  3. guarda el informe con su usuario (o automático, sin usuario), la fecha y hora, el período, el archivo `informes/INF-….pdf` y sus ventas y reservas.

  Si el PDF o el guardado fallan, no queda nada guardado, tampoco el archivo.
- **`siguiente_codigo`** (de ventas) recibe un campo opcional. El informe la llama con `cod_informe`; ventas, reservas, pedidos y consultas no cambian.
- **`html_del_informe`**, en `apps/informes/pdf.py`, completa la plantilla `informes/informe.html` con los números ya escritos:
  - montos con dos decimales;
  - porcentajes y variaciones con su signo y "—";
  - cantidades por unidades o en kg.
- **La plantilla:**
  - **Encabezado:** el logo, "GAMA FERRETERÍA", los datos de relleno, el título y el período.
  - **Pie:** automático o a pedido con el usuario, y "Página X de Y".
  - **Secciones:** las de los modelos del autor. El mensual entra en 3 páginas y el de período en 4; con más de 6 meses, el comparativo va en dos tablas.
  - **Avisos:** sin operaciones y sin ventas.
  - Los estilos van adentro y el logo se lee del disco.
- **Los gráficos se insertan con `|safe`** en la plantilla. Bandit rechaza `mark_safe`, y el SVG lo arma el sistema con sus textos escapados.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `siguiente_codigo` con el parámetro opcional `campo`. |
| `apps/informes/models.py` | `InformeVenta.generar`. |
| `apps/informes/pdf.py` | Nuevo: `html_del_informe` y sus funciones internas (también usa cuatro de `graficos.py`). |
| `apps/informes/templates/informes/informe.html` | Nueva: la plantilla del informe. |
| `static/img/icono_gestiongama_1024.png` | El logo, agregado por el autor. |
| Pruebas | Nuevo: `apps/informes/tests/test_pdf.py`. |
| Documentos | Nuevo: [PRUEBAS_informes_pdf.md](../pruebas/PRUEBAS_informes_pdf.md), con D-1081 a D-1089 (D-1086 corregido al implementar) y CP-1994 a CP-2002. |

## 3. Registros

- [Pruebas_FRoja_Informes_4.md](../pruebas/Pruebas_FRoja_Informes_4.md): las 9 pruebas no cargan (no existe `pdf.py`).
- [Pruebas_FVerde_Informes_4.md](../pruebas/Pruebas_FVerde_Informes_4.md): suite completa, 3862 pasan, 0 fallan y 1 omitida (CP-281). Después, las comprobaciones de la mutación.
- [Pruebas_Mutacion_Informes_4.md](../pruebas/Pruebas_Mutacion_Informes_4.md): 38 de 40 detectados. N06 y N12 quedan sin cubrir por decisión del autor.

## 4. Pendiente

- **El logo pesa 440 KB**, así que cada PDF pesa unos 300 KB. Si hace falta, se puede usar una copia más chica solo para el PDF.
- **Paso 5:** el informe automático del mes pasado (la tarea del día 1 y el correo al gerente).
- **Paso 6:** generarlo a pedido, con el formulario de 2 a 12 meses.
- **Paso 11:** instalar en el servidor el paquete `fonts-liberation`, además de Pango.
- **Pregunta 759**, sin decidir: el autor avisará si se agrega un `poblar_ventas`.
