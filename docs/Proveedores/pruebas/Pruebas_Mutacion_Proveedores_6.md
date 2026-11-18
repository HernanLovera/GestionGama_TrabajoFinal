# Pruebas — Mutación 6 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | El paso 5: los catálogos que llegan por correo (D-847 a D-857): la revisión de la casilla, el remitente, los adjuntos, las fallas, el bloqueo, la tarea, su programación y el comando |
| **Pruebas** | `apps/proveedores/tests/test_buzon.py` (CP-1519 a CP-1534) |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_7.md](Pruebas_FVerde_Proveedores_7.md) |
| **Método** | 34 mutantes de `buzon.py`, la tarea, el comando y la programación (en una copia de `base.py`), en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. Después de la primera corrida se agregaron las pruebas de D-857, aprobadas por el autor, y se volvieron a correr los sobrevivientes. |

---

## 1. Resultado

**Primera corrida: 29 de 34 detectados.** Sobrevivieron 5: B17, B24, B31, B32, B33.

**Con las pruebas de D-857: 34 de 34 detectados.** Los 16 casos del paso (CP-1519 a CP-1534) tienen al menos un mutante propio que los hace fallar.

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| B01 | Sin servidor también se revisa | `buzon.py` | CP-1531, CP-1534 |
| B02 | Sin bloqueo | `buzon.py` | CP-1532 |
| B03 | El bloqueo no vence | `buzon.py` | CP-1532 |
| B04 | El bloqueo vence a la hora | `buzon.py` | CP-1532 |
| B05 | El bloqueo no se libera | `buzon.py` | CP-1530 |
| B06 | Otra llave para el bloqueo | `buzon.py` | CP-1532 |
| B07 | No inicia sesión | `buzon.py` | CP-1519, CP-1530 |
| B08 | Otra carpeta | `buzon.py` | CP-1519 |
| B09 | Todos los correos, no solo los no leídos | `buzon.py` | CP-1519, CP-1520, CP-1521, CP-1522, CP-1523, CP-1524, CP-1525, CP-1526, CP-1527, CP-1528, CP-1529, CP-1530, CP-1532, CP-1533, CP-1534 |
| B10 | No se marcan como leídos | `buzon.py` | CP-1519, CP-1520, CP-1522, CP-1523, CP-1525, CP-1527, CP-1529, CP-1530, CP-1533 |
| B11 | En el orden inverso | `buzon.py` | CP-1527, CP-1529 |
| B12 | No cierra la sesión | `buzon.py` | CP-1519 |
| B13 | Una falla de conexión corta la tarea | `buzon.py` | CP-1530 |
| B14 | Una falla de conexión no queda en el log | `buzon.py` | CP-1530 |
| B15 | El remitente distingue mayúsculas | `buzon.py` | CP-1519 |
| B16 | Se procesan los dados de baja | `buzon.py` | CP-1522 |
| B17 | La extensión distingue mayúsculas | `buzon.py` | CP-1521 (con las pruebas de D-857) |
| B18 | Cualquier adjunto es un catálogo | `buzon.py` | CP-1523, CP-1524 |
| B19 | Con varios catálogos se procesa el primero | `buzon.py` | CP-1525 |
| B20 | Los nombres de los archivos, sin coma | `buzon.py` | CP-1525 |
| B21 | Un catálogo rechazado no se avisa | `buzon.py` | CP-1526 |
| B22 | Una falla inesperada no se avisa | `buzon.py` | CP-1529 |
| B23 | Una falla inesperada no se atiende en el correo | `buzon.py` | CP-1529 |
| B24 | Una falla al procesar un correo corta la revisión | `buzon.py` | CP-1529 (con las pruebas de D-857) |
| B25 | Una falla inesperada no queda en el log | `buzon.py` | CP-1529 |
| B26 | Otro mensaje de la falla inesperada | `buzon.py` | CP-1529 |
| B27 | Otro mensaje de varios catálogos | `buzon.py` | CP-1525 |
| B28 | La tarea no revisa la casilla | `tasks.py` | CP-1533 |
| B29 | La tarea cada 10 minutos | `base.py` | CP-1533 |
| B30 | Otro mensaje del comando | `revisar_catalogos.py` | CP-1534 |
| B31 | Cero correos revisados se informa como no revisada | `revisar_catalogos.py` | CP-1534 (con las pruebas de D-857) |
| B32 | Un corte a mitad de la revisión corta la tarea | `buzon.py` | CP-1530 (con las pruebas de D-857) |
| B33 | Una falla al cerrar la sesión corta la tarea | `buzon.py` | CP-1530 (con las pruebas de D-857) |
| B34 | Devuelve un número aunque no se pudo conectar | `buzon.py` | CP-1530 |

## 2. Observaciones

- **B17** (la extensión distingue mayúsculas): ningún adjunto tenía la extensión en mayúsculas. CP-1521 paso 2 manda LISTA.CSV.
- **B24** (una falla al procesar un correo corta la revisión): las fallas al guardar el catálogo ya se atendían adentro (CP-1529); faltaba una falla antes, al buscar al proveedor. CP-1529 paso 2 la provoca con la base sin responder.
- **B31** (cero correos se informa como no revisada): el comando solo se probaba con un correo. CP-1534 paso 3, con la casilla sin correos nuevos.
- **B32 y B33** (un corte de la conexión a mitad de la revisión, una falla al cerrar la sesión): la casilla simulada no podía provocarlos; ahora puede cortar la conexión en un correo y fallar al cerrar (CP-1530 pasos 4 y 5).
- **B29** (la tarea cada 10 minutos) se aplicó en una copia de `base.py`, que edita el autor; el proyecto no se toca.
- El código no cambió: solo se agregaron las pruebas.
