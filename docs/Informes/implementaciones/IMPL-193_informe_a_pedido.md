# IMPL-193: el informe a pedido

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Informes estadísticos (informe a pedido) |
| **Tipo de cambio** | Paso 6 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21 y 22/11/2026): las respuestas 827 a 851, el documento (852), las pruebas con sus nombres (853), la implementación con sus funciones internas (854), los clientes de ejemplo (855), los mutantes sobrevivientes (856) y los controles agregados (857). |
| **Decisiones** | D-1115 a D-1122 ([PRUEBAS_informes_a_pedido.md](../pruebas/PRUEBAS_informes_a_pedido.md)) |
| **Pruebas** | CP-2026 a CP-2034 (`apps/informes/tests/test_a_pedido.py`) |

---

## 1. Qué se resolvió

- **El botón &quot;Generar informe&quot;** de la pantalla de informes, solo para el gerente. Abre la ventana &quot;Seleccione un período en meses para generar el informe&quot;, con el mes de inicio y el de finalización en formato MM/AAAA.
- **Los controles de los meses:**
  - el formato MM/AAAA, estricto;
  - el mes, de 01 a 12;
  - el año 0000, como error de formato;
  - el inicio, no posterior a la finalización;
  - de 2 a 12 meses;
  - solo meses terminados.

  Sin año mínimo: un período antiguo da un informe sin operaciones.
- **La confirmación:** &quot;¿Está seguro que desea generar un informe de venta desde mayo del 2026 hasta octubre del 2026? Una vez creado, el informe no podrá ser borrado.&quot;, con &quot;Confirmar&quot; y &quot;Cancelar&quot; y sin la X. &quot;Cancelar&quot; vuelve con los meses escritos. Al confirmar, los meses se vuelven a controlar.
- **La generación en segundo plano,** con la tarea de Celery `generar_informe_a_pedido`, porque un informe de 12 meses tarda de 10 a 40 segundos.
  - La pantalla se recarga con &quot;Se está generando el informe de … a …. Cuando esté listo, le llegará por correo y aparecerá en esta lista.&quot;.
  - Cuando está listo, el informe no se abre: se manda por correo al gerente con el PDF y se notifica &quot;Informe de ventas generado&quot;, como operación del gerente y solo para el gerente.
- **Las fallas:**
  - Si falla el correo, el informe queda guardado y se notifica &quot;Informe de ventas sin enviar&quot;.
  - Si falla la generación, no queda nada, se notifica &quot;Informe de ventas no generado&quot; y se le manda al gerente un correo para que lo vuelva a pedir.
- **Un informe a la vez:**
  - Una marca en la caché se pone al confirmar, con `cache.add`, para que dos pedidos simultáneos no pasen los dos.
  - La tarea la quita apenas termina de generar, salga bien o mal, antes de los correos.
  - Si la tarea no termina, la marca vence a los 5 minutos.
  - Mientras está puesta, &quot;Confirmar&quot; dice &quot;Ya se está generando un informe. Espere a que termine para pedir otro.&quot;.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/forms.py` | `PeriodoInformeForm` (con `_primer_dia` y `meses_en_texto`). |
| `apps/informes/tasks.py` | La tarea `generar_informe_a_pedido`; la constante `MARCA_A_PEDIDO`; `_enviar(asunto, cuerpo, informe=None)` (antes solo armaba el correo del mensual, que no cambió) y `_avisar(operacion, detalle, usuario=None)`. |
| `apps/informes/views/a_pedido.py` | Nuevo: `nuevo_informe`, `confirmar_informe`, `volver_informe` y `aplicar_informe`. |
| `apps/informes/views/__init__.py`, `apps/informes/urls.py` | Las vistas nuevas y sus direcciones (`/informes/nuevo/`, `confirmar/`, `volver/`, `aplicar/`). |
| `apps/informes/templates/informes/` | El botón en `informes.html`; nuevas: `partials/_modal_periodo_informe.html` y `partials/_modal_confirmar_informe.html`. |
| `static/css/informes.css` | El botón y la ventana del período. |
| Pruebas | Nuevo: `apps/informes/tests/test_a_pedido.py` (21 pruebas). Además, CP-2003 en `apps/clientes/tests/test_comandos.py`, con los clientes de ejemplo que el autor cambió en `poblar_clientes.py` (respuesta 855). |
| Documentos | Nuevo: [PRUEBAS_informes_a_pedido.md](../pruebas/PRUEBAS_informes_a_pedido.md), con D-1115 a D-1122 y CP-2026 a CP-2034 (CP-2027 a CP-2029 ampliados tras la mutación, respuesta 857). En `Extras/Cambios_pendientes_documentacion3.md`, dos filas del CU-55 en la sección 1.12. En `docs/general/pruebas/PRUEBAS_datos_de_ventas.md`, D-1090 y CP-2003 con los clientes nuevos. |

## 3. Registros

- [Pruebas_FRoja_Informes_7.md](../pruebas/Pruebas_FRoja_Informes_7.md): las 19 pruebas fallan (no existían las ventanas ni la tarea).
- [Pruebas_FVerde_Informes_7.md](../pruebas/Pruebas_FVerde_Informes_7.md): suite completa, 3904 pasan, 0 fallan y 1 omitida (CP-281). Después de ampliar CP-2027 a CP-2029 (21 pruebas) se volvieron a correr las de informes en el proyecto: pasan las 88.
- [Pruebas_Mutacion_Informes_7.md](../pruebas/Pruebas_Mutacion_Informes_7.md): 53 de 53 detectados.

## 4. Para tener en cuenta

- **En la computadora del autor:** para que el informe a pedido se genere tiene que correr el worker de Celery, con Redis. El beat solo hace falta para lo programado.
- **En el servidor:** el worker ya corre como servicio. El pedido de la pantalla termina enseguida, así que el corte de 60 segundos de Gunicorn y Nginx no lo afecta.

## 5. Pendiente

- **El módulo de notificaciones:** mostrar al gerente las notificaciones del informe.
- **Paso 9** del plan: el admin y la limpieza.
