# Pruebas — Mutación 1 — Informes

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | El modelo del informe, sus ventas y sus reservas (D-1047 a D-1049) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_models.py` |
| **Ejecución anterior** | — (es la primera del módulo) |
| **Implementación** | [IMPL-185](../implementaciones/IMPL-185_modelo_de_informes.md) |
| **Método** | 28 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla del modelo o de la migración, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**28 de 28 detectados.** La primera corrida dejó dos sobrevivientes: D02 (al borrar el usuario, se borran sus informes) y D03 (al borrar el informe, se borran sus ventas), porque el informe de la gerente en CP-1965 tenía una venta y una reserva, y cualquiera de los dos vínculos lo protegía igual. Con la respuesta 705 del autor, CP-1965 usa un informe solo con una venta, otro solo con una reserva y uno de la gerente sin ninguna; se volvieron a correr los mutantes de borrado: detectados.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| M01 | sin el formato del código en el modelo | `models.py` | Detectado (CP-1960) |
| M02 | el código no es único en el modelo | `models.py` | Detectado (CP-1960) |
| M03 | el usuario sin relación con el automático | `models.py` | Detectado (CP-1961) |
| M04 | el período puede empezar cualquier día | `models.py` | Detectado (CP-1962) |
| M05 | el período puede terminar cualquier día | `models.py` | Detectado (CP-1962) |
| M06 | el comienzo puede ser posterior al fin | `models.py` | Detectado (CP-1962) |
| M07 | el archivo admite 201 caracteres | `models.py` | Detectado (CP-1963) |
| M08 | el archivo admite 199 caracteres | `models.py` | Detectado (CP-1963) |
| M09 | el archivo fuera de la carpeta de los informes | `models.py` | Detectado (CP-1959) |
| M10 | el archivo no es obligatorio en el modelo | `models.py` | Detectado (CP-1963) |
| B01 | la base no controla el formato del código | `0001_inicial.py` | Detectado (CP-1960) |
| B02 | la base no controla el usuario | `0001_inicial.py` | Detectado (CP-1961) |
| B03 | la base no controla el comienzo del período | `0001_inicial.py` | Detectado (CP-1962) |
| B04 | la base no controla el fin del período | `0001_inicial.py` | Detectado (CP-1962) |
| B05 | la base no controla el orden del período | `0001_inicial.py` | Detectado (CP-1962) |
| B06 | la base no controla el archivo vacío | `0001_inicial.py` | Detectado (CP-1963) |
| B07 | el código no es único en la base | `0001_inicial.py` | Detectado (CP-1960) |
| B08 | la base admite un archivo de 201 caracteres | `0001_inicial.py` | Detectado (CP-1963) |
| V01 | una venta repetida en el modelo | `models.py` | Detectado (CP-1964) |
| V02 | una reserva repetida en el modelo | `models.py` | Detectado (CP-1964) |
| V03 | una venta repetida en la base | `0001_inicial.py` | Detectado (CP-1964) |
| V04 | una reserva repetida en la base | `0001_inicial.py` | Detectado (CP-1964) |
| D01 | al borrar el usuario, el informe queda sin usuario | `models.py` | Detectado (CP-1965) |
| D02 | al borrar el usuario, se borran sus informes | `models.py` | Detectado (CP-1965), con los datos de CP-1965 reacomodados después de la primera corrida (respuesta 705) |
| D03 | al borrar el informe, se borran sus ventas | `models.py` | Detectado (CP-1965), con los datos de CP-1965 reacomodados después de la primera corrida (respuesta 705) |
| D04 | al borrar el informe, se borran sus reservas | `models.py` | Detectado (CP-1965) |
| D05 | al borrar la venta, sale del informe | `models.py` | Detectado (CP-1965) |
| D06 | al borrar la reserva, sale del informe | `models.py` | Detectado (CP-1965) |
