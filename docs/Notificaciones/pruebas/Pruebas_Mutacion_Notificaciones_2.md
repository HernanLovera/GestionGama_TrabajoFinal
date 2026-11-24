# Pruebas — Mutación 2 — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | El panel de notificaciones (D-1244 a D-1253) |
| **Pruebas** | Para cada mutante: `apps/notificaciones/tests/test_panel.py` (CP-2205 a CP-2219) |
| **Ejecución anterior** | [Pruebas_Mutacion_Notificaciones_1.md](Pruebas_Mutacion_Notificaciones_1.md) |
| **Implementación** | [IMPL-211](../implementaciones/IMPL-211_panel_de_notificaciones.md) |
| **Método** | Mutantes en una copia del proyecto igual a él, sobre el filtro de las pestañas y &quot;Ver más&quot; (`forms.py`), los conteos (`servicios.py`), las vistas (`views/panel.py`), la sesión (`apps/comun/middleware.py`), la fecha (`templatetags/notificaciones.py`), las plantillas del panel y las instrucciones del botón (`templates/partials/notificaciones.html`). Cada uno cambia una regla, se corren las pruebas del panel y se restaura el archivo. La base de prueba se crea de nuevo en cada corrida. Sin mutantes, no falla ninguna. |

---

## 1. Primera corrida: 40 de 43 detectados

Sobrevivieron tres, y el autor decidió (respuestas 1116 a 1118):

| Mutante | Qué cambia | Decisión |
|---|---|---|
| F04 | &quot;Gestión&quot; también para el empleado | El control era redundante: solo se buscan las notificaciones que le llegaron al usuario, y al empleado nunca le llegan por &quot;Gestión&quot;. Se quitó del código (1116); el mutante ya no corresponde. |
| F07 | &quot;Ver más&quot; sin desempatar por número las de la misma fecha y hora | Caso nuevo, CP-2219 (1117). |
| B03 | la consulta cada 10 segundos aunque la pestaña no esté a la vista | CP-2218 verifica que la condición esté junto a cada consulta (1118). |

## 2. Segunda corrida, con el código final: 42 de 42 detectados

| Mutante | Qué cambia | Resultado |
|---|---|---|
| F01 | &quot;Todas&quot; trae también las de &quot;Gestión&quot; | Detectado (CP-2205) |
| F02 | &quot;Leídas&quot; trae todas | Detectado (CP-2206) |
| F03 | &quot;No leídas&quot; trae todas | Detectado (CP-2208) |
| F05 | las notificaciones de todos los usuarios | Detectado (CP-2205, CP-2206, CP-2209, CP-2214) |
| F06 | &quot;Ver más&quot; repite la última | Detectado (CP-2209, CP-2210, CP-2213, CP-2219) |
| F07 | &quot;Ver más&quot; sin desempatar por número | Detectado (CP-2219) |
| F08 | de a 49 | Detectado (CP-2208, CP-2209, CP-2210, CP-2213, CP-2219) |
| F09 | &quot;Ver más&quot; con 50 justas | Detectado (CP-2209) |
| F10 | de la más antigua a la más reciente | Detectado (CP-2205, CP-2208, CP-2209, CP-2210, CP-2213) |
| F11 | sin pestaña es &quot;No leídas&quot; | Detectado (CP-2205) |
| F12 | &quot;Ver más&quot; desde la anteúltima | Detectado (CP-2209, CP-2210, CP-2213, CP-2219) |
| F13 | &quot;Ver más&quot; por posición | Detectado (CP-2209, CP-2210) |
| S01 | el punto cuenta también las de &quot;Gestión&quot; | Detectado (CP-2215) |
| S02 | el número de &quot;Gestión&quot; también para el empleado | Detectado (CP-2215) |
| S03 | el punto cuenta las leídas | Detectado (CP-2211, CP-2215, CP-2216) |
| V01 | abrir la de otro usuario | Detectado (CP-2207, CP-2214) |
| V02 | abrir no la marca como leída | Detectado (CP-2211, CP-2215) |
| V03 | abrir por GET | Detectado (CP-2212) |
| V04 | la consulta del punto renueva la sesión | Detectado (CP-2216) |
| V05 | la lista sin sesión | Detectado (CP-2217) |
| V06 | el punto sin sesión | Detectado (CP-2216, CP-2217) |
| M01 | el middleware renueva siempre | Detectado (CP-2216) |
| M02 | el decorador no marca el pedido | Detectado (CP-2216) |
| T01 | sin &quot;Hoy&quot; | Detectado (CP-2205, CP-2213) |
| T02 | &quot;Ayer&quot; es anteayer | Detectado (CP-2205, CP-2213) |
| T03 | la fecha sin la hora | Detectado (CP-2205, CP-2213) |
| T04 | la hora sin pasar a la de Argentina | Detectado (CP-2205, CP-2213) |
| P01 | sin leer al revés | Detectado (CP-2205, CP-2208, CP-2211, CP-2213) |
| P02 | la ventana no actualiza la notificación de la lista | Detectado (CP-2211) |
| P03 | la ventana no actualiza el punto | Detectado (CP-2211) |
| P04 | &quot;Gestión&quot; sin su número | Detectado (CP-2211, CP-2215) |
| P05 | el punto siempre en 0 | Detectado (CP-2211, CP-2215, CP-2216) |
| P06 | sin &quot;Ver más&quot; | Detectado (CP-2208, CP-2209, CP-2210, CP-2213, CP-2219) |
| P07 | otro texto sin notificaciones | Detectado (CP-2206, CP-2214) |
| P08 | la ventana muestra también la operación | Detectado (CP-2211) |
| B01 | consulta cada 15 segundos | Detectado (CP-2218) |
| B02 | no consulta al volver a la pestaña | Detectado (CP-2218) |
| B03 | consulta aunque la pestaña no esté a la vista | Detectado (CP-2218) |
| B04 | &quot;Gestión&quot; para todos | Detectado (CP-2214) |
| B05 | al abrir el panel pide &quot;No leídas&quot; | Detectado (CP-2218) |
| B06 | el rótulo &quot;Leidos&quot; | Detectado (CP-2218) |
| B07 | no consulta al cargar | Detectado (CP-2218) |

## 3. Sobrevivientes

Ninguno.
