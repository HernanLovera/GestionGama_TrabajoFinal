# IMPL-192: la pantalla de informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos (la pantalla de informes) |
| **Tipo de cambio** | Pasos 7 y 8 del plan del módulo, juntos: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/11/2026): las respuestas 810 a 821, el documento y las pruebas (822), la dirección con el número interno (823), la implementación con sus funciones internas y la propiedad `nombre_del_periodo` (824), los mutantes sobrevivientes (825) y los controles agregados (826). La línea del módulo en `config/urls.py` la agregó el autor. |
| **Decisiones** | D-1106 a D-1114 ([PRUEBAS_informes_pantalla.md](../pruebas/PRUEBAS_informes_pantalla.md)) |
| **Pruebas** | CP-2018 a CP-2025 (`apps/informes/tests/test_vistas_informes.py`) |

---

## 1. Qué se resolvió

- **La pantalla de informes** (`/informes/`), solo para el gerente. La entrada "Informes" del menú lateral lleva a ella. A cualquier otro usuario, cada dirección del módulo le dice "No tiene acceso a los informes.".
- **La lista:**
  - Columnas: Código, Tipo (Automático o A pedido), Período ("Octubre 2026" o "Mayo 2026 a Octubre 2026"), Fecha de creación, Hora de creación y Generado por (el gerente, o "Sistema").
  - La acción es "Ver".
  - Del más reciente al más viejo, 15 por página, con la cantidad de resultados.
  - Los meses se nombran como en el PDF y en el correo ("Septiembre"). Lo hace la propiedad `InformeVenta.nombre_del_periodo`, porque el idioma del sistema escribe "Setiembre".
- **La búsqueda por código y el filtro por día de creación** (en hora de Argentina):
  - se combinan;
  - con HTMX reemplazan solo la tabla y el contador;
  - quedan en la dirección y se conservan al pasar de página;
  - "Limpiar filtros" borra los dos.
- **La ventana del informe:**
  - Muestra el PDF en el visor del navegador (`<object>`), con el texto para el navegador que no puede mostrarlo.
  - El botón "Descargar" baja "INF-00000001.pdf" y muestra "Se descargó el informe INF-00000001.".
  - El PDF para mostrar es la única dirección que se puede ver dentro de una página del propio sistema. La descarga, como el resto del sistema, no.
- **El archivo que no está:**
  - La ventana dice "No se encontró el archivo del informe INF-00000001.", sin el PDF ni "Descargar".
  - El PDF y la descarga vuelven a la pantalla con ese aviso.
- **Un informe que no existe:**
  - "Ver" dice "El informe no existe.".
  - El PDF y la descarga dan "no encontrado", como la descarga del catálogo de proveedores (respuesta 824).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/forms.py` | Nuevo: `FiltroInformesForm` (la búsqueda y la fecha). |
| `apps/informes/urls.py` | Nuevo: `informes:informes`, `informes:ver_informe`, `informes:pdf_informe` e `informes:descargar_informe`. |
| `apps/informes/views/__init__.py`, `apps/informes/views/informes.py` | Nuevos: las vistas `informes`, `ver_informe`, `pdf_informe` y `descargar_informe`, con las funciones internas `aviso`, `tiene_archivo` y `entregar_pdf`. |
| `apps/informes/models.py` | La propiedad `nombre_del_periodo`. Sin migración. |
| `apps/informes/templates/informes/` | Nuevas: `informes.html`, `partials/_tabla_informes.html` y `partials/_modal_informe.html`. |
| `static/css/informes.css` | Nuevo: la ventana del informe y su visor. |
| `templates/partials/sidebar.html` | La entrada "Informes" lleva a la pantalla y queda marcada en el módulo. |
| `config/urls.py` | La línea del módulo (agregada por el autor). |
| Pruebas | Nuevo: `apps/informes/tests/test_vistas_informes.py`. |
| Documentos | Nuevo: [PRUEBAS_informes_pantalla.md](../pruebas/PRUEBAS_informes_pantalla.md), con D-1106 a D-1114 y CP-2018 a CP-2025 (CP-2020 y CP-2024 ampliados tras la mutación, respuesta 826). En `Extras/Cambios_pendientes_documentacion3.md`, las filas del CU-56 y el CU-57 en la sección 1.12. |

## 3. Registros

- [Pruebas_FRoja_Informes_6.md](../pruebas/Pruebas_FRoja_Informes_6.md): las 8 pruebas fallan (no existían las direcciones del módulo).
- [Pruebas_FVerde_Informes_6.md](../pruebas/Pruebas_FVerde_Informes_6.md): suite completa, 3885 pasan, 0 fallan y 1 omitida (CP-281). Después de ampliar CP-2020 y CP-2024 se volvieron a correr las pruebas de informes en el proyecto: pasan las 67.
- [Pruebas_Mutacion_Informes_6.md](../pruebas/Pruebas_Mutacion_Informes_6.md): 40 de 43 detectados. V09 es equivalente; F02 y T05 quedan sin prueba.

## 4. Pendiente

- **Paso 6:** generar el informe a pedido (CU-55), con el formulario de 2 a 12 meses y el botón en esta pantalla.
