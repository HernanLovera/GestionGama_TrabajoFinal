# Pruebas — Mutación 3 — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | A quién le llega cada notificación (D-1255 a D-1260) |
| **Pruebas** | Para cada mutante: `apps/notificaciones/tests/test_destinatarios.py` (CP-2220 a CP-2227) |
| **Ejecución anterior** | [Pruebas_Mutacion_Notificaciones_2.md](Pruebas_Mutacion_Notificaciones_2.md) |
| **Implementación** | [IMPL-212](../implementaciones/IMPL-212_destinatarios_de_las_notificaciones.md) |
| **Método** | Mutantes en una copia del proyecto igual a él, sobre `apps/notificaciones/destinatarios.py`: quiénes son los usuarios activos, cada camino de las fallas, las reglas, el canal &quot;Gestión&quot;, los repetidos, una fila de la tabla, las sesiones y cómo se encuentra al gerente. Cada uno cambia una regla, se corren las pruebas de los destinatarios y se restaura el archivo. La base de prueba se crea de nuevo en cada corrida. Sin mutantes, no falla ninguna. |

---

## 1. Primera corrida: 14 de 15 detectados

Sobrevivió D02 (&quot;todos&quot; sin mirar si el usuario está dado de baja). Era equivalente: la restricción de la base `usuario_estado_coherente_con_la_baja` no admite un usuario activo dado de baja, así que el filtro por estado ya los dejaba afuera y el de la baja no cambiaba nada. El autor decidió quitar el filtro redundante y dejar un comentario (respuesta 1133); el mutante ya no corresponde.

## 2. Segunda corrida, con el código final: 14 de 14 detectados

| Mutante | Qué cambia | Resultado |
|---|---|---|
| D01 | todos los usuarios, también los inactivos | Detectado (CP-2222) |
| D03 | todos sin mirar el estado (los registros pendientes y los dados de baja) | Detectado (CP-2222) |
| D04 | la falla de un usuario sigue la regla de la operación | Detectado (CP-2225) |
| D05 | la falla de una sesión le llega al usuario | Detectado (CP-2226) |
| D06 | lo que hace el sistema en lugar de un usuario no le llega al gerente | Detectado (CP-2220) |
| D07 | las operaciones de &quot;nadie&quot; le llegan al gerente por &quot;Gestión&quot; | Detectado (CP-2224) |
| D08 | &quot;quien la hizo y el gerente&quot;, sin el gerente | Detectado (CP-2221) |
| D09 | sin el canal &quot;Gestión&quot; | Detectado (CP-2220 a CP-2223, CP-2225, CP-2226) |
| D10 | repetidos por &quot;Personal&quot; | Detectado (CP-2221) |
| D11 | la llegada de pedido, solo a quien la hizo | Detectado (CP-2227) |
| D12 | la falla del cierre de sesión, al usuario | Detectado (CP-2226) |
| D13 | el gerente es cualquier usuario activo | Detectado (CP-2220 a CP-2223, CP-2225, CP-2226) |
| D14 | las fallas del sistema, solo por &quot;Gestión&quot; | Detectado (CP-2220, CP-2226) |
| D15 | la falla del sistema en una operación de &quot;nadie&quot; no se notifica | Detectado (CP-2226) |

## 3. Sobrevivientes

Ninguno.
