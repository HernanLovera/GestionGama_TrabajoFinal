# IMPL-194: el admin y los recorridos completos de informes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Informes estadísticos (el admin, la limpieza y los recorridos completos) |
| **Tipo de cambio** | Pasos 9 y 10 del plan del módulo, juntos (respuesta del autor del 22/11/2026), con dos correcciones de la ventana del período: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11/2026): las respuestas 858 a 863, el documento y el nombre `nombre_del_archivo` (864), las pruebas con las correcciones (865), la implementación y la corrección de lo esperado en CP-2037 (866), el mutante sobreviviente (867) y el control corregido (868). |
| **Decisiones** | D-1123 a D-1126 ([PRUEBAS_informes_modelos.md](../pruebas/PRUEBAS_informes_modelos.md)); D-1127 ([PRUEBAS_informes_pantalla.md](../pruebas/PRUEBAS_informes_pantalla.md)); el agregado a D-1115 ([PRUEBAS_informes_a_pedido.md](../pruebas/PRUEBAS_informes_a_pedido.md)) |
| **Pruebas** | CP-2035 a CP-2037 (`apps/informes/tests/test_admin.py`); CP-2038 (`test_automatico.py`), CP-2039 (`test_a_pedido.py`), CP-2040 y CP-2041 (`test_vistas_informes.py`); CP-2026 ampliado |

---

## 1. Qué se resolvió

- **Los informes en el admin, solo para consultar.**
  - La lista muestra el código, si es automático, el comienzo y el fin del período, el usuario y la fecha y hora de creación, del más reciente al más viejo. Se filtra por automático y se busca por código.
  - El detalle es de solo lectura, con las ventas y las reservas del informe.
  - El archivo se muestra como texto, sin enlace, con el método `nombre_del_archivo`: los PDF no son públicos y el proyecto no define `MEDIA_URL`.
  - Desde el admin no se agrega, modifica ni borra nada, y nada se anuncia.
- **La limpieza no cambia.** `poblar_ventas --limpiar` ya borra los informes (D-1097). `poblar_inventario --limpiar` no los toca, porque no impiden borrar productos (D-1045).
- **Los recorridos completos** de CU-54 a CU-57: CP-2038 a CP-2041, también en `Extras/Casos_recorrido_por_CU.md`. CU-58 y CU-59 no llevan recorrido, porque ya los cubren CP-2024 y CP-2025.
- **Dos correcciones del autor en la ventana del período:**
  - los campos toman el estilo de las otras ventanas, con la clase `modal-campo`;
  - &quot;Aceptar&quot;, &quot;Confirmar&quot; y &quot;Cancelar&quot; muestran la pantalla de carga (sin `data-sin-carga`).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/admin.py` | Nuevo: `InformeVentaAdmin` (con `nombre_del_archivo`), `InformeVenVentaInline` e `InformeVenReservaInline`. |
| `apps/informes/templates/informes/partials/_modal_periodo_informe.html` | La clase `modal-campo` en las filas; el formulario sin `data-sin-carga`. |
| `apps/informes/templates/informes/partials/_modal_confirmar_informe.html` | El formulario sin `data-sin-carga`. |
| `static/css/informes.css` | La fila del período, sobre el estilo de `modal-campo`. |
| Pruebas | Nuevo: `apps/informes/tests/test_admin.py`. Los recorridos en `test_automatico.py`, `test_a_pedido.py` y `test_vistas_informes.py`; CP-2026 ampliado. |
| Documentos | D-1123 a D-1127 y CP-2035 a CP-2041, en los documentos de pruebas de informes; el agregado a D-1115 y a CP-2026; `Extras/Casos_recorrido_por_CU.md` (los 4 recorridos). |

## 3. Registros

- [Pruebas_FRoja_Informes_8.md](../pruebas/Pruebas_FRoja_Informes_8.md): fallan 4 (el admin y CP-2026); los 4 recorridos pasan, porque recorren funciones ya implementadas.
- [Pruebas_FVerde_Informes_8.md](../pruebas/Pruebas_FVerde_Informes_8.md): suite completa, 3913 pasan, 0 fallan y 1 omitida (CP-281). Después de corregir CP-2037 (respuesta 868) se volvieron a correr las de informes: pasan las 95.
- [Pruebas_Mutacion_Informes_8.md](../pruebas/Pruebas_Mutacion_Informes_8.md): 13 de 13 detectados.

## 4. Pendiente

- **Paso 11 del plan, el despliegue:** Pango y las fuentes para WeasyPrint en el servidor, y el worker y el beat de Celery con la tarea del informe mensual.
