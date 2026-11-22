# Pruebas — Mutación 2 — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Alcance** | El cálculo de los datos del informe (D-1059 a D-1067) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_calculo.py` (CP-1972 a CP-1983) |
| **Ejecución anterior** | [Pruebas_Mutacion_Informes_1.md](Pruebas_Mutacion_Informes_1.md) |
| **Implementación** | [IMPL-187](../implementaciones/IMPL-187_calculo_del_informe.md) |
| **Método** | 44 mutantes sobre `apps/informes/servicios.py`, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**43 de 44 detectados.** C06 sobrevivió porque la condición que cambia sobraba: con la respuesta 748 a del autor se quitó del código.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| C01 | la exitosa anulada en el mismo mes cuenta como exitosa | Detectado (CP-1972, CP-1974, CP-1978, CP-1979, CP-1981) |
| C02 | el comienzo del mes no cuenta | Detectado (CP-1972) |
| C03 | el primer momento del mes siguiente cuenta | Detectado (CP-1972) |
| C04 | la anulada cuenta por la fecha de la venta | Detectado (CP-1972, CP-1974 a CP-1977, CP-1982, CP-1983) |
| C05 | la reserva cuenta por la fecha en que se hizo | Detectado (CP-1973) |
| C06 | las pendientes cuentan (sin la condición del estado) | Sobrevivió: equivalente; condición quitada (respuesta 748 a) |
| C07 | toda reserva cuenta como exitosa | Detectado (CP-1973) |
| C08 | registradas sin las anuladas | Detectado (CP-1972, CP-1975, CP-1982) |
| C09 | los meses en hora UTC | Detectado (CP-1972) |
| C10 | los meses terminan el día 28 | Detectado (los 12 casos) |
| I01 | la anulada de un mes anterior no devuelve lo que sumó | Detectado (CP-1974, CP-1975, CP-1977, CP-1982) |
| I02 | toda anulada devuelve lo que sumó | Detectado (CP-1974) |
| I03 | la devolución no devuelve la pérdida bajo costo | Detectado (CP-1974) |
| I04 | el resultado neto sin las anulaciones | Detectado (CP-1974, CP-1975, CP-1977, CP-1982) |
| I05 | el margen sin las pérdidas bajo costo | Detectado (CP-1974, CP-1975) |
| I06 | sin facturación el margen es 0 | Detectado (CP-1974 a CP-1977, CP-1982) |
| I07 | el redondeo trunca | Detectado (CP-1975, CP-1977, CP-1981) |
| I08 | el total no suma las pérdidas bajo costo | Detectado (los 12 casos) |
| I09 | la facturación suma también las anuladas del mes | Detectado (CP-1974, CP-1975, CP-1977, CP-1978, CP-1981, CP-1982) |
| A01 | el anterior tiene un mes más | Detectado (CP-1976, CP-1977) |
| A02 | el anterior es el mismo período del año anterior | Detectado (CP-1976, CP-1977, CP-1982) |
| A03 | la variación divide por el anterior con su signo | Detectado (CP-1977) |
| A04 | la variación sobre el actual | Detectado (CP-1974, CP-1976, CP-1977, CP-1982) |
| A05 | la variación del margen al revés | Detectado (CP-1977) |
| A06 | la variación de las exitosas con la facturación | Detectado (CP-1977) |
| P01 | los productos incluyen las anuladas | Detectado (CP-1978, CP-1979) |
| P02 | el nombre de la primera venta | Detectado (CP-1978) |
| P03 | la categoría propia del producto | Detectado (CP-1978) |
| P04 | ninguno por peso | Detectado (CP-1978) |
| P05 | los empates sin el nombre | Detectado (CP-1978) |
| P06 | ordenados por cantidad | Detectado (CP-1978, CP-1980) |
| P07 | una venta con descuento por producto | Detectado (CP-1979) |
| P08 | el promedio sin ponderar | Detectado (CP-1979) |
| P09 | sin los descuentos otorgados | Detectado (CP-1979) |
| P10 | el historial de todas las ventas | Detectado (CP-1979) |
| R01 | la menor facturación repite los de la mayor | Detectado (CP-1980) |
| R02 | la menor facturación de mayor a menor | Detectado (CP-1980) |
| R03 | la mayor facturación con cuatro | Detectado (CP-1980) |
| K01 | los ítems cuentan cada renglón | Detectado (CP-1981) |
| K02 | los ítems cuentan cada venta una vez | Detectado (CP-1981) |
| K03 | las categorías de menor a mayor | Detectado (CP-1981) |
| K04 | la categoría de segundo nivel | Detectado (CP-1978, CP-1981) |
| S01 | sin operaciones mira solo las ventas | Detectado (CP-1982) |
| V01 | se vinculan solo las exitosas | Detectado (CP-1982, CP-1983) |
| V02 | las ventas sin ordenar | Detectado (CP-1983) |

## 2. Observaciones

- **C06:** el cálculo buscaba las reservas de cada mes por su estado (confirmada o anulada) y por su fecha de finalización. Una pendiente nunca tiene fecha de finalización (el modelo y la base lo impiden, D-1054), así que la condición del estado sobraba y ninguna prueba la puede distinguir: la base no deja guardar el caso. Se quitó (respuesta 748 a), como el control redundante de la limpieza de inventario (respuesta 223); el estado se sigue usando para separar las confirmadas de las anuladas.
- **Método:** las primeras 10 corridas recreaban la base de pruebas en cada una; las otras 34 la reusaron (`--reuse-db`). La corrida interrumpida para cambiarlo dejó la copia con un mutante a medias: se restauró desde el proyecto antes de seguir.
