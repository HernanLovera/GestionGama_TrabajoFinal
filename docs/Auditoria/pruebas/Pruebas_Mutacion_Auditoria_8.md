# Pruebas — Mutación 8 — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | Los logs de las sesiones (D-1182 a D-1186) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_registro.py`, `apps/usuarios/tests/test_auditoria_sesiones.py`, `apps/usuarios/tests/test_sesion.py` y `apps/usuarios/tests/test_google.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_7.md](Pruebas_Mutacion_Auditoria_7.md) |
| **Implementación** | [IMPL-203](../implementaciones/IMPL-203_logs_de_las_sesiones.md) |
| **Método** | 14 mutantes en una copia del proyecto igual a él: 4 sobre las instancias (`apps/usuarios/auditoria.py`), 5 sobre el inicio y el cierre (`views/sesion.py` y `views/google.py`), 3 sobre el bloqueo (`forms.py`) y 2 sobre la sesión vencida (`tasks.py`). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**14 de 14 detectados.**

| Mutante | Qué cambia | Resultado |
|---|---|---|
| A01 | el inicio sin el dispositivo | Detectado (CP-2139) |
| A02 | el bloqueo sin el dispositivo | Detectado (CP-2141) |
| A03 | la sesión vencida sin su usuario | Detectado (CP-2144) |
| A04 | la sesión vencida con la última actividad mal | Detectado (CP-2144) |
| S01 | el inicio con contraseña como de Google | Detectado (CP-2139) |
| S02 | el inicio con Google como con contraseña | Detectado (CP-2139) |
| S03 | el inicio sigue aunque falle su log | Detectado (CP-2140) |
| S04 | el cierre sin su log | Detectado (CP-2143) |
| S05 | la falla del cierre anunciada como realizada | Detectado (CP-2143) |
| B01 | el bloqueo con otra duración | Detectado (CP-2141) |
| B02 | el bloqueo con otra cantidad de intentos | Detectado (CP-2141) |
| B03 | la falla del bloqueo anunciada como realizada | Detectado (CP-2142) |
| V01 | la sesión vencida sin su log | Detectado (CP-2144, CP-2145) |
| V02 | la sesión vencida que falla se borra igual | Detectado (CP-2145) |
