# Pruebas — Mutación 9 — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | La pantalla de los logs (D-1188 a D-1204) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_vistas_logs.py` (CP-2146 a CP-2163) |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_8.md](Pruebas_Mutacion_Auditoria_8.md) |
| **Implementación** | [IMPL-204](../implementaciones/IMPL-204_pantalla_de_logs.md) |
| **Método** | 52 mutantes en una copia del proyecto igual a él: 10 sobre los filtros (`apps/auditoria/forms.py`), 25 sobre lo que muestra la ventana (`apps/auditoria/presentacion.py`: 10 sobre los nombres, 9 sobre los valores y 6 sobre las celdas y las instancias), 3 sobre el campo que conserva el orden (`apps/auditoria/campos.py`), 7 sobre las vistas (`views/logs.py`) y 7 sobre las plantillas y el menú. Cada uno cambia una regla, se corren las pruebas y se restaura el archivo; C01 (la columna como `jsonb`) se corre creando la base de prueba, y después se la vuelve a crear sin el mutante. Sin mutantes, no falla ninguna. Base de prueba propia (`mutaud9`). |

---

## 1. Resultado

**47 de 52 detectados y 5 equivalentes.** En la primera corrida, 46 detectados: de los 6 que sobrevivieron, 5 son equivalentes (respuesta 1027) y V07 mostró que faltaba un caso (un texto con forma de fecha que no existe); se agregó a CP-2161 y se volvió a correr: detectado.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| F01 | la búsqueda por el comienzo del ID, no por lo que contiene | Detectado (CP-2154) |
| F02 | el filtro por tipo no restringe | Detectado (CP-2149, CP-2150) |
| F03 | el filtro por módulo no restringe | Detectado (CP-2151, CP-2155) |
| F04 | el filtro por fecha no restringe | Detectado (CP-2152) |
| F05 | Sistema trae los logs con usuario | Detectado (CP-2153) |
| F06 | el filtro por usuario no restringe | Detectado (CP-2153) |
| F07 | los usuarios por nombre y no por apellido | Detectado (CP-2153) |
| F08 | el usuario dado de baja sin su marca | Detectado (CP-2153) |
| F09 | sin la opción Sistema | Detectado (CP-2153) |
| F10 | la fecha en otro formato | Detectado (CP-2152, CP-2155) |
| N01 | el código del producto con el nombre de su modelo | Detectado (CP-2157, CP-2158, CP-2160) |
| N02 | el usuario con el nombre de su modelo | Detectado (CP-2158, CP-2160) |
| N03 | el nombre del usuario con el nombre de su modelo | Detectado (CP-2160) |
| N04 | el porcentaje de descuento con el nombre de su modelo | Equivalente (respuesta 1027): El primer modelo con el campo ya lo llama &quot;porcentaje de descuento&quot;: el nombre es el mismo. La equivalencia sigue sirviendo si mañana se agrega antes un modelo que lo llame distinto (respuesta 1011). |
| N05 | la ganancia con el nombre de su modelo | Equivalente (respuesta 1027): El primer modelo con el campo ya lo llama &quot;ganancia (%)&quot;: el nombre es el mismo, por el mismo motivo que N04. |
| N06 | la fecha y hora de registro con el nombre de su modelo | Detectado (CP-2159, CP-2160) |
| N07 | los lotes con el nombre de la orden de pago | Detectado (CP-2158) |
| N08 | también los campos de Django | Equivalente (respuesta 1027): Ningún campo de Django (sesiones, admin, permisos) se llama como un dato de los logs: no cambia ningún nombre. |
| N09 | sin la primera letra en mayúscula | Detectado (CP-2157, CP-2158, CP-2159, CP-2160, CP-2161, CP-2162) |
| N10 | los guiones bajos se dejan | Detectado (CP-2161) |
| V01 | el vacío como None | Detectado (CP-2158, CP-2159, CP-2161) |
| V02 | verdadero sin traducir | Detectado (CP-2161) |
| V03 | falso sin traducir | Detectado (CP-2157, CP-2161) |
| V04 | la fecha sin dar vuelta | Detectado (CP-2158, CP-2161) |
| V05 | la fecha y hora sin pasar a la hora local | Equivalente (respuesta 1027): Todas las fechas con hora se guardan ya en hora de Argentina (`timezone.localtime(...).isoformat()`): pasarlas a la hora local no las cambia. |
| V06 | la fecha y hora sin los segundos | Detectado (CP-2159) |
| V07 | una fecha que no existe da error | Detectado (CP-2161); sobrevivió en la primera corrida: se agregó el caso a CP-2161 (respuesta 1027) |
| V08 | sin el punto de miles | Detectado (CP-2157, CP-2158) |
| V09 | los decimales con punto | Detectado (CP-2157, CP-2158) |
| I01 | la lista vacía sin guion | Detectado (CP-2161) |
| I02 | los valores sueltos en una sola línea | Detectado (CP-2161) |
| I03 | las instancias en el orden de Antes | Detectado (CP-2158) |
| I04 | las filas en el orden de Después | Equivalente (respuesta 1027): Cuando una instancia está en los dos lados, cada operación guarda los mismos datos en el mismo orden en los dos: el orden de las filas sale igual. |
| I05 | se resalta también en un alta o una baja | Detectado (CP-2158, CP-2159) |
| I06 | nunca se resalta | Detectado (CP-2157, CP-2158, CP-2161) |
| C01 | la columna como jsonb | Detectado (CP-2157, CP-2158, CP-2159, CP-2160, CP-2161, CP-2163) |
| C02 | el dato se envía como jsonb | Detectado (CP-2157, CP-2158, CP-2159, CP-2160, CP-2161, CP-2163) |
| C03 | el dato leído se vuelve a convertir | Detectado (CP-2147, CP-2148, CP-2150, CP-2151, CP-2152, CP-2153, CP-2154, CP-2155, CP-2157, CP-2158, CP-2159, CP-2160, CP-2161, CP-2162, CP-2163) |
| W01 | la pantalla para cualquiera | Detectado (CP-2146) |
| W02 | la ventana para cualquiera | Detectado (CP-2146) |
| W03 | 16 logs por página | Detectado (CP-2149) |
| W04 | del más viejo al más reciente | Detectado (CP-2148, CP-2149, CP-2150, CP-2151, CP-2152, CP-2153, CP-2154, CP-2155) |
| W05 | siempre dice que hay logs | Detectado (CP-2156) |
| W06 | las páginas sin los filtros | Detectado (CP-2149) |
| W07 | el log que no existe sin su aviso | Detectado (CP-2156) |
| T01 | la hora sin los segundos | Detectado (CP-2148) |
| T02 | la fila que cambió sin resaltar | Detectado (CP-2157, CP-2158, CP-2161) |
| T03 | el contador no se actualiza al filtrar | Detectado (CP-2150, CP-2151, CP-2152, CP-2153, CP-2154) |
| T04 | el menú sin llevar a la pantalla | Detectado (CP-2146, CP-2162) |
| T05 | la búsqueda con otra pausa | Detectado (CP-2154) |
| T06 | Limpiar filtros no vacía el usuario | Detectado (CP-2155) |
| T07 | el tipo elegido no queda marcado | Detectado (CP-2155) |
