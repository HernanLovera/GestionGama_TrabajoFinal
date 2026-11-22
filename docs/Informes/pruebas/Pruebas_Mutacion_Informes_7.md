# Pruebas — Mutación 7 — Informes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | El informe a pedido (D-1115 a D-1121) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_a_pedido.py` (CP-2026 a CP-2034) y `apps/informes/tests/test_automatico.py` (CP-2011 a CP-2017, porque el informe automático usa las mismas funciones del correo y de las notificaciones) |
| **Ejecución anterior** | [Pruebas_Mutacion_Informes_6.md](Pruebas_Mutacion_Informes_6.md) |
| **Implementación** | [IMPL-193](../implementaciones/IMPL-193_informe_a_pedido.md) |
| **Método** | 53 mutantes sobre el formulario del período (`apps/informes/forms.py`), las vistas (`apps/informes/views/a_pedido.py`), la tarea y sus funciones internas (`apps/informes/tasks.py`) y las plantillas de la pantalla, la ventana del período y la confirmación, en una copia del proyecto igual a él (con su propia base de pruebas, reusada entre corridas): cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**53 de 53 detectados.** En la primera corrida, 49: F05, A05, P07 y P10 sobrevivieron y se agregaron los controles que los detectan (respuesta 856).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| F01 | el mes con un dígito | Detectado (CP-2027) |
| F02 | el año con dos dígitos | Detectado (CP-2027) |
| F03 | el mes 13 es válido | Detectado (CP-2027) |
| F04 | el mes 00 es válido | Detectado (CP-2027) |
| F05 | sin el control del año 0000 | Detectado (CP-2027), con el control agregado (respuesta 856) |
| F06 | el mismo mes como posterior | Detectado (CP-2028) |
| F07 | un solo mes es válido | Detectado (CP-2028) |
| F08 | 13 meses es válido | Detectado (CP-2028) |
| F09 | los meses contados sin el último | Detectado (CP-2028, CP-2030, CP-2031, CP-2032, CP-2033, CP-2034) |
| F10 | el mes en curso es válido | Detectado (CP-2028) |
| F11 | el fin del período, el primer día del mes | Detectado (CP-2030, CP-2031, CP-2032, CP-2033) |
| F12 | los meses del texto con mayúscula | Detectado (CP-2028, CP-2029, CP-2030, CP-2034) |
| F13 | el mes vacío con el error de Django | Detectado (CP-2027) |
| A01 | la ventana sin el control del gerente | Detectado (CP-2026) |
| A02 | Aceptar sin el control del gerente | Detectado (CP-2026) |
| A03 | volver sin el control del gerente | Detectado (CP-2026) |
| A04 | Confirmar sin el control del gerente | Detectado (CP-2026) |
| A05 | Confirmar sin volver a controlar los meses | Detectado (CP-2028), con el control agregado (respuesta 856) |
| A06 | sin la marca | Detectado (CP-2034) |
| A07 | la marca dura 10 minutos | Detectado (CP-2034) |
| A08 | la marca dura 4 minutos | Detectado (CP-2034) |
| A09 | la tarea con el fin como comienzo | Detectado (CP-2030, CP-2031, CP-2032, CP-2033) |
| A10 | el mensaje con los meses al revés | Detectado (CP-2030, CP-2034) |
| A11 | Confirmar no recarga la pantalla | Detectado (CP-2028, CP-2030, CP-2034) |
| A12 | volver con la ventana vacía | Detectado (CP-2029) |
| T01 | no quita la marca | Detectado (CP-2030, CP-2032, CP-2033) |
| T02 | quita la marca solo si sale bien | Detectado (CP-2033) |
| T03 | el informe sin el usuario | Detectado (CP-2030) |
| T04 | sin la notificación de no generado | Detectado (CP-2033) |
| T05 | el detalle de no generado con mayúscula | Detectado (CP-2033) |
| T06 | sin el correo de la falla | Detectado (CP-2033) |
| T07 | el asunto de la falla sin el período | Detectado (CP-2033) |
| T08 | el correo de la falla con los meses al revés | Detectado (CP-2033) |
| T09 | el asunto del informe sin el período | Detectado (CP-2030, CP-2031) |
| T10 | el cuerpo sin el apellido | Detectado (CP-2030) |
| T11 | el correo del informe sin el PDF | Detectado (CP-2030, CP-2031) |
| T12 | falla el correo y se notifica generado | Detectado (CP-2032) |
| T13 | generado también si falla el correo | Detectado (CP-2032) |
| T14 | la notificación de generado sin el usuario | Detectado (CP-2030) |
| T15 | el detalle de generado con mayúscula | Detectado (CP-2030) |
| T16 | las notificaciones sin el usuario | Detectado (CP-2030, CP-2032, CP-2033) |
| T17 | los correos sin la despedida | Detectado (CP-2011) |
| T18 | el detalle de sin enviar con mayúscula | Detectado (CP-2032) |
| P01 | los campos sin la guía | Detectado (CP-2026) |
| P02 | sin los errores de cada mes | Detectado (CP-2027) |
| P03 | sin los errores del período | Detectado (CP-2028) |
| P04 | la ventana no conserva lo escrito | Detectado (CP-2027, CP-2028, CP-2029) |
| P05 | sin el texto de 2 a 12 meses | Detectado (CP-2026) |
| P06 | la confirmación con la X | Detectado (CP-2029) |
| P07 | la confirmación no lleva el mes de inicio | Detectado (CP-2029), con el control agregado (respuesta 856) |
| P08 | la confirmación sin el aviso de que no se borra | Detectado (CP-2028, CP-2029) |
| P09 | el botón no abre la ventana | Detectado (CP-2026) |
| P10 | Cancelar de la confirmación pide la generación | Detectado (CP-2029), con el control agregado (respuesta 856) |

## 2. Observaciones

- **F05** (respuesta 856.1): se agregó a CP-2027 el año 0000 (&quot;05/0000&quot; / &quot;10/0000&quot;), que da el error de formato (respuesta 854.6).
- **A05** (respuesta 856.2): se agregó a CP-2028 confirmar directamente un período no válido: vuelve la ventana con el error, no se pide la generación y no queda la marca.
- **P07 y P10** (respuestas 856.3 y 856.4): se agregó a CP-2029 que la confirmación lleve ocultos los meses y que &quot;Confirmar&quot; y &quot;Cancelar&quot; vayan a sus direcciones.
- Los cambios se agregaron al documento y a las pruebas, aprobados por el autor (respuesta 857).
- **T17** lo detecta CP-2011 (el correo del informe automático), porque `_enviar` es común a los dos informes.
