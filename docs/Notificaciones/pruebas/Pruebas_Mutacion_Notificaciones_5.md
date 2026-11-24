# Pruebas — Mutación 5 — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | Los avisos de los casos de uso y la limpieza de las notificaciones (D-1271 a D-1274) |
| **Pruebas** | Para cada mutante: `apps/notificaciones/tests/test_limpieza.py`, `apps/notificaciones/tests/test_destinatarios.py` y las pruebas de los correos que fallan de `apps/proveedores/tests/test_vistas_consulta_manual.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Notificaciones_4.md](Pruebas_Mutacion_Notificaciones_4.md) |
| **Implementación** | [IMPL-214](../implementaciones/IMPL-214_avisos_y_limpieza_de_las_notificaciones.md) |
| **Método** | 9 mutantes en una copia del proyecto igual a él: 5 sobre la tarea de la limpieza (`apps/notificaciones/tasks.py`), 2 sobre la tabla (`destinatarios.py`), 1 sobre el aviso de los correos de la consulta (`apps/proveedores/tasks.py`) y 1 sobre la programación de la tarea (`config/settings/base.py`). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. La base de prueba se crea de nuevo en cada corrida. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**9 de 9 detectados.**

| Mutante | Qué cambia | Resultado |
|---|---|---|
| L01 | borra solo las de más de 30 días (no las de 30 justos) | Detectado (CP-2241, CP-2242) |
| L02 | borra a los 31 días | Detectado (CP-2241, CP-2242) |
| L03 | borra a los 29 días | Detectado (CP-2241) |
| L04 | borra solo las leídas | Detectado (CP-2241, CP-2242) |
| L05 | no borra nada | Detectado (CP-2241, CP-2242) |
| D01 | &quot;Correo no enviado&quot;, solo al gerente | Detectado (CP-2227, CP-2240) |
| D02 | &quot;Correos de consulta no enviados&quot;, solo al gerente | Detectado (CP-2227, CP-2239) |
| P01 | el aviso de los correos de la consulta, sin el usuario que la hizo | Detectado (CP-1616, paso 1 de CP-2239) |
| B01 | la tarea programada a otra hora | Detectado (CP-2243) |

## 2. Sobrevivientes

Ninguno.
