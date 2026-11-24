# IMPL-217: los datos sueltos de los logs y la pantalla de carga

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Auditoría (la ventana del log y el reporte) y Notificaciones (la pantalla de carga) |
| **Tipo de cambio** | Dos defectos que encontró el autor al probar el sistema: decisiones, pruebas, fase roja, corrección (fase verde) y verificación por mutación, en un mismo ciclo (respuesta 1184) |
| **Aprobado por** | Autor del proyecto (24/11/2026): las respuestas 1181 a 1186; corregir las pruebas con formas inventadas (1187, 1190); los documentos (1188); las pruebas y sus nombres (1189); el código y sus nombres (1191). |
| **Decisiones** | D-1281 (`docs/Notificaciones/pruebas/PRUEBAS_notificaciones_panel.md`) y D-1282 ([PRUEBAS_auditoria_pantalla_logs.md](../pruebas/PRUEBAS_auditoria_pantalla_logs.md)) |
| **Pruebas** | CP-2246, CP-2247 y CP-2172; con las formas reales, CP-2042, CP-2044 y CP-2053 |

---

## 1. Qué se resolvió

- **El log de la modificación de la fórmula no se podía ver.** Guarda un dato suelto, &quot;productos recalculados&quot;, y la ventana del log y el reporte esperaban solo objetos con sus datos: la ventana daba error y no se abría, y un reporte de un período con ese log no se generaba. Ahora los datos sueltos se muestran juntos en un bloque &quot;Datos de la operación&quot;.
- **Se revisaron los logs reales de las 72 operaciones:** 71 se veían bien; la fórmula era la única con una forma distinta.
- **La pantalla de carga se iba antes de tiempo.** Al confirmar una operación larga, como el recálculo de los precios al modificar la fórmula, la consulta del punto de las notificaciones (cada 10 segundos) la ocultaba mientras la operación seguía, y su ventana quedaba abierta sin ella. Ahora los pedidos marcados para no mostrarla tampoco la ocultan.
- **Las pruebas de auditoría con formas inventadas se corrigieron.** Las del modelo (CP-2042, CP-2044), la de los datos protegidos (CP-2053) y la del reporte sin identificación (CP-2172) usaban logs con formas que el sistema nunca guarda. Esa es la razón por la que no detectaron el defecto. Ahora usan las formas que guarda cada operación.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/presentacion.py` | `partes_del_log` (separa los objetos de los datos sueltos) y `DATOS_DE_LA_OPERACION`; la ventana (`instancias_del_log`) muestra el bloque de los datos sueltos. |
| `apps/auditoria/reporte.py` | `detalle_del_log` muestra el bloque de los datos sueltos. |
| `static/js/cargando.js` | `ocultarAlTerminar`: el final de un pedido marcado con `data-sin-carga` no oculta la pantalla de carga. |
| Pruebas | CP-2246 en `test_vistas_logs.py`; CP-2247 y CP-2172 en `test_reporte_pdf.py`; las formas reales en `conftest.py`, `test_models.py` y `test_registro.py`. |
| Documentos | D-1281 en el documento del panel; D-1282 y CP-2246 en el de la pantalla de logs; CP-2247 y CP-2172 en el del reporte; CP-2042, CP-2044 y CP-2053 en los del modelo y del registro. |

## 3. Registros

- [Pruebas_FRoja_Auditoria_15.md](../pruebas/Pruebas_FRoja_Auditoria_15.md): 3 fallan y 105 pasan.
- [Pruebas_FVerde_Auditoria_15.md](../pruebas/Pruebas_FVerde_Auditoria_15.md): 153 pasan (auditoría y notificaciones, a pedido del autor).
- [Pruebas_Mutacion_Auditoria_14.md](../pruebas/Pruebas_Mutacion_Auditoria_14.md): 8 de 8 detectados.

## 4. Pendiente

- **Verificar a mano** la pantalla de carga al modificar la fórmula (Ctrl+F5 para tomar el JavaScript nuevo).
- **En el servidor:** subir estos cambios con el despliegue de notificaciones (paso 9); los logs de la fórmula que ya tiene se van a poder ver.
