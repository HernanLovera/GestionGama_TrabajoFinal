# IMPL-211: el panel de notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones (el panel) |
| **Tipo de cambio** | Paso 2 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1095 a 1111 (con la consulta cada 10 segundos, la ventana que marca como leída y los filtros pedidos al servidor); los detalles 1112; el documento y la sección 1.14; las pruebas y sus nombres (1113); la implementación y sus nombres, con el filtro de plantilla (1114); el cambio de `base.py`, hecho por el autor (1108, 1115); las decisiones sobre los sobrevivientes de la mutación (1116 a 1118). |
| **Decisiones** | D-1244 a D-1254 ([PRUEBAS_notificaciones_panel.md](../pruebas/PRUEBAS_notificaciones_panel.md)) |
| **Pruebas** | CP-2205 a CP-2219 (`apps/notificaciones/tests/test_panel.py`) |

---

## 1. Qué se resolvió

- **El punto de aviso sin recargar la página.**
  - Se consulta al cargar cada página, cada 10 segundos mientras la pestaña del navegador está a la vista, y apenas se vuelve a ella.
  - Cuenta las notificaciones personales sin leer.
  - Al gerente, además, le actualiza el rótulo &quot;Gestión (n)&quot;.
  - La consulta no muestra la pantalla de carga y no renueva la sesión. Cuando la sesión vence, lleva la pestaña al inicio de sesión con el aviso de sesión vencida.
- **La lista de cada pestaña** (&quot;Todas&quot;, &quot;Leídas&quot;, &quot;No leídas&quot; y, solo para el gerente, &quot;Gestión&quot;):
  - se le pide al servidor al abrir el panel y al tocar cada pestaña;
  - trae las 50 más recientes, y &quot;Ver más&quot; trae las siguientes contando desde la última mostrada, así no se saltea ninguna;
  - de cada notificación muestra hasta dos líneas del mensaje, la fecha (&quot;Hoy, 09:14&quot;, &quot;Ayer, 17:02&quot; o &quot;01/11/2026 09:14&quot;) y si está leída.
- **La ventana de cada notificación:**
  - tiene solo el mensaje completo y la X;
  - abrirla, por POST, es lo único que marca la notificación como leída, y solo en el canal desde el que se abrió;
  - sin recargar, se actualizan la notificación en la lista, el punto y &quot;Gestión (n)&quot;;
  - cada usuario solo puede abrir las suyas.
- **Lo que se quitó del panel de ejemplo:**
  - el botón &quot;Marcar todo como leído&quot;;
  - las notificaciones de ejemplo y el filtro en el navegador.

  Los rótulos de las pestañas quedan en femenino y con tildes.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/notificaciones/` | Nuevos: `forms.py` (`FiltroNotificacionesForm.pagina`, `NOTIFICACIONES_POR_PAGINA`, `PESTANAS`), `servicios.py` (`pendientes`), `urls.py` (`lista`, `abrir`, `punto`), `views/__init__.py` y `views/panel.py`, `templatetags/notificaciones.py` (`fecha_de_notificacion`) y las plantillas `notificaciones/partials/_item.html`, `_lista.html`, `_ventana.html`, `_punto.html` y `_rotulo_gestion.html`. |
| `apps/comun/middleware.py` | Nuevos: el decorador `sin_renovar_sesion` y `SesionMiddleware`, el de Django sin guardar la sesión en los pedidos marcados. |
| `config/settings/base.py` | `SesionMiddleware` en lugar del middleware de sesiones de Django (cambio hecho por el autor). |
| `config/urls.py` | `notificaciones/`. |
| `templates/partials/notificaciones.html` | El panel conectado al servidor: el botón con su consulta, las pestañas, la lista y el JavaScript para abrir, cerrar y elegir pestaña. |
| `static/css/notificaciones.css` | El punto controlado por su propio atributo; el mensaje en dos líneas; &quot;Ver más&quot; y la ventana. Se quitaron los estilos de &quot;Marcar todo como leído&quot; y del filtro en el navegador. |
| Pruebas | Nuevo: `apps/notificaciones/tests/test_panel.py`. |
| Documentos | Nuevo: [PRUEBAS_notificaciones_panel.md](../pruebas/PRUEBAS_notificaciones_panel.md), con D-1244 a D-1254 y CP-2205 a CP-2219. En `Extras/Cambios_pendientes_documentacion3.md`, cuatro filas de CU-118 en la sección 1.14. |

## 3. Registros

- [Pruebas_FRoja_Notificaciones_2.md](../pruebas/Pruebas_FRoja_Notificaciones_2.md): 14 fallan (no existían las direcciones; el panel era el de ejemplo).
- [Pruebas_FVerde_Notificaciones_2.md](../pruebas/Pruebas_FVerde_Notificaciones_2.md): suite completa, 4124 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Notificaciones_2.md](../pruebas/Pruebas_Mutacion_Notificaciones_2.md): 40 de 43 en la primera corrida; con las decisiones 1116 a 1118, 42 de 42.

## 4. Pendiente

- **Paso 4:** que el punto se actualice al instante con las operaciones del propio usuario.
- **Paso 8:** el recorrido completo de CU-118.
- **En el servidor (paso 9):** el cambio de `base.py` llega con el código; no hay migración en este paso.
