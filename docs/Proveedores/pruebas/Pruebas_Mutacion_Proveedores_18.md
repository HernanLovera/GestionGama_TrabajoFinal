# Pruebas — Mutación 18 — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | Paso 9, el cierre, el análisis y finalizar la consulta (D-975 a D-984): el análisis, el cierre al responder el último y a las 48 horas, finalizar, las bajas con una respondida, la regla de la base, las tareas, el correo y las pantallas |
| **Pruebas** | Para cada mutante: `test_models.py`, `test_tablas.py`, `test_vistas_consultas.py` y `test_vistas_respuesta.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_17.md](Pruebas_Mutacion_Proveedores_17.md) |
| **Implementación** | [IMPL-169](../implementaciones/IMPL-169_cierre_y_comparacion.md) |
| **Método** | 25 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. La regla de la base se cambia en la migración. |

---

## 1. Resultado

**24 de 25 detectados.** C03 sobrevive: `cerrar()` cierra a la hora justa del vencimiento si faltan respuestas. CP-1797 prueba el límite con `cerrar_vencidas`, que a esa hora no llega a mirar la consulta; el caso que lo detectaría (un proveedor que responde a la hora justa mientras faltan otros) se propuso y el autor decidió no agregarlo (respuesta 496).

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| A01 | un proveedor sin correo cuenta como que no respondió | `models.py` | Detectado (CP-1795, CP-1803, CP-1807) |
| A02 | una oferta sin nada disponible cuenta como oferta | `models.py` | Detectado (CP-1796, CP-1799, CP-1807, CP-1809) |
| A03 | no ordena primero por la cantidad disponible | `models.py` | Detectado (CP-1799, CP-1803, CP-1807) |
| A04 | no desempata por el nombre | `models.py` | Detectado (CP-1799) |
| A05 | cuenta como consultados a los que no les llegó el correo | `models.py` | Detectado (CP-1795, CP-1807) |
| C01 | cierra una consulta que no está pendiente | `models.py` | Detectado (CP-1804) |
| C02 | espera también a los que no recibieron el correo | `models.py` | Detectado (CP-1795, CP-1803) |
| C03 | a la hora justa del vencimiento ya cierra | `models.py` | Sobrevive: ningún caso responde a la hora justa del vencimiento con otros proveedores pendientes; el autor decidió no agregarlo (respuesta 496) |
| C04 | sin ofertas queda respondida | `models.py` | Detectado (CP-1796, CP-1797, CP-1809) |
| C05 | no pide el correo | `models.py` | Detectado (CP-1794, CP-1796, CP-1803, CP-1804, CP-1812) |
| C06 | no bloquea la consulta al cerrarla | `models.py` | Detectado (CP-1804) |
| C07 | cierra también las que no vencieron | `models.py` | Detectado (CP-1582, CP-1586, CP-1588, CP-1798, CP-1810) |
| C08 | responder no cierra la consulta | `models.py` | Detectado (CP-1794, CP-1795, CP-1796, CP-1800, CP-1801, CP-1803, CP-1809, CP-1812) |
| F01 | finaliza una que no está respondida | `models.py` | Detectado (CP-1800, CP-1811) |
| P01 | una respondida no impide la baja del proveedor | `models.py` | Detectado (CP-1801) |
| P02 | una respondida no impide la baja del producto | `servicios.py` | Detectado (CP-1801) |
| B01 | la base no acepta Respondida | `0008_consulta_respondida.py` | Detectado (CP-1418, CP-1731, CP-1794, CP-1795, CP-1797, CP-1798, CP-1799, CP-1800, CP-1801, CP-1802, CP-1803, CP-1804, CP-1805, CP-1806, CP-1807, CP-1808, CP-1811, CP-1812) |
| T01 | la tarea no cierra nada | `tasks.py` | Detectado (CP-1802) |
| T02 | el correo de una automática no va al gerente | `tasks.py` | Detectado (CP-1803) |
| T03 | el correo no nombra a los que no recibieron la consulta | `tasks.py` | Detectado (CP-1803) |
| V01 | la pestaña no cierra las vencidas | `views/consultas.py` | Detectado (CP-1805) |
| V02 | muestra el análisis de una pendiente | `views/consultas.py` | Detectado (CP-1810) |
| V03 | el botón de finalizar sin el permiso | `views/consultas.py` | Detectado (CP-1808) |
| V04 | el botón de finalizar también en una finalizada | `views/consultas.py` | Detectado (CP-1808, CP-1809) |
| V05 | Ver no aparece en las respondidas | `_tabla_consultas.html` | Detectado (CP-1805, CP-1806, CP-1812) |
