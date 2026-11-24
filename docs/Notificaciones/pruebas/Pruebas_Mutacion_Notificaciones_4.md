# Pruebas — Mutación 4 — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | El registro de las notificaciones (D-1262 a D-1268) |
| **Pruebas** | Para cada mutante: `apps/notificaciones/tests/test_registro.py` (CP-2228 a CP-2238) |
| **Ejecución anterior** | [Pruebas_Mutacion_Notificaciones_3.md](Pruebas_Mutacion_Notificaciones_3.md) |
| **Implementación** | [IMPL-213](../implementaciones/IMPL-213_registro_de_las_notificaciones.md) |
| **Método** | 18 mutantes en una copia del proyecto igual a él: 14 sobre el receptor (`apps/notificaciones/receptores.py`), uno sobre su carga (`apps.py`), dos sobre el disparador del botón (`templates/partials/notificaciones.html`) y uno que vuelve a poner `solo_gerente` en un anuncio (`apps/clientes/tasks.py`). Cada uno cambia una regla, se corren las pruebas del registro y se restaura el archivo. La base de prueba se crea de nuevo en cada corrida. Sin mutantes, no falla ninguna. |

---

## 1. Primera corrida: 14 de 18 detectados

- **C01** estaba mal armado: agregaba `solo_gerente` a la definición de la función que anuncia, no a un anuncio. Corregido (lo agrega dentro del anuncio), se detecta (CP-2236).
- Sobrevivieron tres, y el autor decidió (respuestas 1146 a 1148):

| Mutante | Qué cambia | Decisión |
|---|---|---|
| R03 | el mensaje repite el punto del detalle | Se deja que no lo repita, se agrega a D-1263 y se suma CP-2238 (1146). |
| R04 | la notificación se crea sin esperar a que se confirme la transacción | Se mantiene la espera (D-1264) y CP-2232 verifica que antes de confirmarse no hay notificación (1147). |
| R07 | la operación fuera de la tabla no corta (sigue y falla al buscar su regla) | CP-2231 verifica que quede solo el aviso, sin ningún error (1148). |

## 2. Con los cambios: 18 de 18 detectados

| Mutante | Qué cambia | Resultado |
|---|---|---|
| R01 | el mensaje sin el nombre | Detectado (CP-2228, CP-2230, CP-2234) |
| R02 | la falla sin &quot;No se pudo completar&quot; | Detectado (CP-2230) |
| R03 | el punto del detalle repetido | Detectado (CP-2238) |
| R04 | sin esperar a que se confirme la transacción | Detectado (CP-2232) |
| R05 | la falla al crear rompe la operación | Detectado (CP-2233) |
| R06 | la operación fuera de la tabla, sin aviso | Detectado (CP-2231) |
| R07 | la operación fuera de la tabla sigue de largo | Detectado (CP-2231) |
| R08 | la regla &quot;nadie&quot; crea la notificación sin copias | Detectado (CP-2231) |
| R09 | otro nombre para el sistema | Detectado (CP-2229, CP-2235) |
| R10 | otra fecha y hora | Detectado (CP-2228) |
| R11 | siempre salió bien | Detectado (CP-2230) |
| R12 | sin el usuario | Detectado (CP-2228, CP-2230, CP-2234) |
| R13 | todas las copias por &quot;Personal&quot; | Detectado (CP-2228, CP-2229, CP-2230, CP-2234, CP-2235) |
| R14 | las copias sin el destinatario de la tabla | Detectado (CP-2228, CP-2229, CP-2230, CP-2234, CP-2235) |
| A01 | el receptor no se carga | Detectado (CP-2228 a CP-2231, CP-2233 a CP-2235) |
| B01 | el botón no consulta después de cada pedido | Detectado (CP-2237) |
| B02 | el botón consulta también después de sus propios pedidos | Detectado (CP-2237) |
| C01 | vuelve `solo_gerente` a un anuncio | Detectado (CP-2236) |

R03, R04 y R07 se corrieron de nuevo con las pruebas cambiadas; C01, con el mutante corregido. Los demás no dependen de esos cambios.

## 3. Sobrevivientes

Ninguno.
