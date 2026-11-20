# Pruebas — Mutación 21 — Proveedores

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Paso 10a: la consulta automática (`Consulta.consulta_automatica`), su correo, el punto de contacto `iniciar_reposicion_automatica` y el tope de la cantidad de reposición en inventario (D-1036 a D-1038) |
| **Pruebas** | Para cada mutante: las clases de la sección 25 de `apps/proveedores/tests/test_models.py`, `apps/proveedores/tests/test_vistas_consulta_manual.py` (el correo de la manual) y, en inventario, las de CP-85, CP-110, CP-1308, CP-232, CP-1304 y CP-1305 |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_20.md](Pruebas_Mutacion_Proveedores_20.md) |
| **Implementación** | [IMPL-181](../implementaciones/IMPL-181_consulta_automatica.md) |
| **Método** | 19 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**18 de 19 detectados.** P13 (los proveedores registrados en otro orden) sobrevive: el orden en que se guardan las respuestas no se ve en ningún lado (la tarea de los correos, el análisis y &quot;Ver consulta&quot; ordenan por nombre); el autor lo aceptó como equivalente (respuesta 675 a).

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| P01 | una automática respondida no impide otra | `models.py` | Detectado (CP-1943) |
| P02 | una consulta manual también la impide | `models.py` | Detectado (CP-1943) |
| P03 | sin controlar el pedido pendiente | `models.py` | Detectado (CP-1943) |
| P04 | también los proveedores dados de baja | `models.py` | Detectado (CP-1942, CP-1946, CP-1947) |
| P05 | todos los proveedores activos | `models.py` | Detectado (CP-1942, CP-1944, CP-1946, CP-1947) |
| P06 | consulta 1 unidad en vez de la cantidad de reposición | `models.py` | Detectado (CP-110, CP-1942, CP-1945, CP-1946, CP-1947, CP-232) |
| P07 | sin bloquear el producto | `models.py` | Detectado (CP-1945) |
| P08 | no pide la tarea de los correos | `models.py` | Detectado (CP-1942, CP-1943, CP-1947) |
| P09 | la falta de proveedores se anuncia como éxito | `models.py` | Detectado (CP-1944) |
| P10 | el anuncio sin la cantidad | `models.py` | Detectado (CP-1942, CP-1947) |
| P11 | la consulta queda como manual | `models.py` | Detectado (CP-110, CP-1942, CP-1943, CP-1945, CP-1946, CP-1947, CP-232) |
| P12 | sin proveedores, otro mensaje | `models.py` | Detectado (CP-1944) |
| P13 | los proveedores sin orden | `models.py` | Sobrevivió: equivalente, aceptado por el autor (respuesta 675 a) |
| T01 | el correo de la automática con la presentación de la manual | `tasks.py` | Detectado (CP-1942, CP-1947) |
| S01 | el punto de contacto no hace nada | `servicios.py` | Detectado (CP-110, CP-1946, CP-1947, CP-232) |
| I01 | el modelo sin el tope de 100.000 | `models.py` | Detectado (CP-1308) |
| I02 | la base sin la regla del tope | `0011_tope_de_la_cantidad_de_reposicion.py` | Detectado (CP-85) |
| I03 | la modificación acepta más de 100.000 | `forms.py` | Detectado (CP-1305) |
| I04 | el alta acepta más de 100.000 | `forms.py` | Detectado (CP-1304) |
