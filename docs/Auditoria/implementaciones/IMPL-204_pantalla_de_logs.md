# IMPL-204: la pantalla de los logs de auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría (paso 4): la pantalla de los logs (CU-63 a CU-67) |
| **Tipo de cambio** | Paso 4 del plan del módulo: decisiones, maquetas, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1000 a 1019 y las maquetas (1006, 1008, 1009); el documento y las filas de `Extras` (1020); los nombres de los datos y el orden (1021, 1022); las pruebas y sus nombres (1023); guardar las instancias como `json` (1024 d); D-1204, CP-2163, la implementación, sus nombres y el permiso para la migración (1026); los mutantes sobrevivientes (1027). |
| **Decisiones** | D-1188 a D-1204 ([PRUEBAS_auditoria_pantalla_logs.md](../pruebas/PRUEBAS_auditoria_pantalla_logs.md)) |
| **Pruebas** | CP-2146 a CP-2163 (`apps/auditoria/tests/test_vistas_logs.py`) |

---

## 1. Qué se resolvió

- **La pantalla de logs**, en `/auditoria/`, desde la entrada &quot;Auditoria&quot; del menú, solo para el gerente. Tiene dos pestañas: &quot;Logs&quot; y &quot;Reportes&quot;, que llevará a su pantalla en el paso 7.
- **La lista**: ID del log, fecha, hora con segundos, tipo de operación, operación, módulo, usuario (o &quot;Sistema&quot;) y &quot;Ver&quot;; del más reciente al más viejo, 15 por página, con la cantidad de resultados.
- **Los filtros**, que se combinan y quedan en la dirección: la búsqueda por ID (los que lo contienen, con una pausa de 0,4 s), el tipo de operación (sin &quot;Consulta&quot;), el módulo (pedido del autor), la fecha (en hora de Argentina) y el usuario, con &quot;Sistema&quot; y los dados de baja. &quot;Limpiar filtros&quot; los vacía.
- **La ventana de cada log**: sus datos y una tabla por instancia, con Antes y Después. Cada dato aparece con el nombre de su campo en el modelo (7 equivalencias fijas) y sus valores con el formato del sistema; las listas, como tablas internas o un valor por renglón; resaltadas las filas que cambiaron.
- **Las instancias en su orden** (D-1204): se guardan como `json`, que conserva el orden en que se registraron. Con `jsonb` (lo que usa Django) la base las reordenaba y la ventana no podía mostrarlas en orden.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/campos.py` | Nuevo: `JSONConOrden`, la columna `json`; envía el dato como texto JSON (Django lo marcaba como `jsonb`) y lo lee ya convertido. |
| `apps/auditoria/models.py` | Las dos instancias del log, con `JSONConOrden`. |
| `apps/auditoria/migrations/0002_instancias_en_orden.py` | Nueva: el tipo de las dos columnas pasa a `json`. |
| `apps/auditoria/forms.py` | Nuevo: `FiltroLogsForm`, con las opciones de los filtros, `filtros()` y `filtrar()`. |
| `apps/auditoria/presentacion.py` | Nuevo: `nombres_de_los_campos`, `con_mayuscula`, `nombre_del_dato`, `con_formato`, `celda` e `instancias_del_log`. |
| `apps/auditoria/views/` y `apps/auditoria/urls.py` | Nuevos: las vistas `logs` y `ver_log`; las direcciones `auditoria:logs` y `auditoria:ver_log`. |
| `config/urls.py` | La dirección `auditoria/`. |
| `templates/partials/sidebar.html` | La entrada &quot;Auditoria&quot; lleva a la pantalla y se marca activa. |
| Plantillas | Nuevas: `auditoria/logs.html`, `partials/_tabla_logs.html`, `_modal_log.html` y `_celda_log.html`. |
| `static/css/auditoria.css` | Nuevo: la pestaña deshabilitada, la ventana del log, el resaltado y las tablas internas. |
| Pruebas | Nueva: `apps/auditoria/tests/test_vistas_logs.py` (18 pruebas). |
| Documentos | Nuevo: [PRUEBAS_auditoria_pantalla_logs.md](../pruebas/PRUEBAS_auditoria_pantalla_logs.md), con D-1188 a D-1204 y CP-2146 a CP-2163. En `Extras/Cambios_pendientes_documentacion3.md`, tres filas en la sección 1.13 (CU-64, el CU nuevo del filtro por módulo y CU-66); en `Extras/Casos_recorrido_por_CU.md`, CP-2162 (CU-63). |
| Base de desarrollo | La migración, aplicada con el permiso del autor, después del respaldo `respaldos/gamagestion_antes_auditoria_json_20261123.dump`. |

## 3. Problemas al implementar

- **El orden de los datos.** Las 5 pruebas de la ventana fallaron en la copia porque `jsonb` reordena las claves. Se avisó al autor, que eligió `json` (1024 d) después de comparar las opciones (ordenar por el modelo, una columna aparte con el orden). El orden que se había decidido en D-1198 y 1022 no se podía cumplir con `jsonb`: no se había verificado cómo guarda la base esos datos antes de proponerlo.
- **El campo propio.** Cambiar solo el tipo de columna no alcanzaba: Django envía el dato como `jsonb` y la base lo habría reordenado antes de guardarlo. El campo lo envía como texto JSON.
- **Una séptima equivalencia de nombres.** Al revisar todos los datos de los logs apareció `lotes`, que se llamaba como un campo de la orden de pago (&quot;lotes apartados&quot;); se agregó &quot;Lotes&quot; (1021).
- **Datos de prueba corregidos antes de aprobar el documento**: campos que no existen y nombres que no coincidían con los modelos.
- **La base de prueba compartida.** La copia y el proyecto usan la misma: la primera fase roja de CP-2163 la reusó con las columnas ya en `json` y falló por otro motivo; se repitió creándola.
- **Un caso que faltaba**, descubierto por la mutación (V07): un texto con forma de fecha que no existe se muestra tal cual; se agregó a CP-2161 (1027).
- **Ruff** marcó cuatro líneas largas en las pruebas; las acomodó black.

## 4. Registros

- [Pruebas_FRoja_Auditoria_9.md](../pruebas/Pruebas_FRoja_Auditoria_9.md): 17 fallan, como se esperaba; después, CP-2163.
- [Pruebas_FVerde_Auditoria_9.md](../pruebas/Pruebas_FVerde_Auditoria_9.md): suite completa, 4054 pasan, 1 falla esperada (CP-2138, por el reporte de auditoría) y 1 omitida (CP-281).
- [Pruebas_Mutacion_Auditoria_9.md](../pruebas/Pruebas_Mutacion_Auditoria_9.md): 47 de 52 detectados y 5 equivalentes.

## 5. Pendiente

- **Paso 5:** el modelo del PDF del reporte, que pasa el autor.
- **Paso 6:** el reporte de auditoría y su log, con su caso en la tabla de CP-2138, y la mutación de CP-2138.
- **Paso 7:** la pestaña &quot;Reportes&quot;, con su pantalla.
- **Paso 8:** las acciones del admin de todos los módulos (D-1166).
