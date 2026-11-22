# Pruebas — Mutación 3 — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Alcance** | Los gráficos del informe (D-1070 a D-1078) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_graficos.py` (CP-1984 a CP-1993) |
| **Ejecución anterior** | [Pruebas_Mutacion_Informes_2.md](Pruebas_Mutacion_Informes_2.md) |
| **Implementación** | [IMPL-188](../implementaciones/IMPL-188_graficos_del_informe.md) |
| **Método** | 50 mutantes sobre `apps/informes/graficos.py`, en una copia del proyecto igual a él (con su propia base de pruebas, reusada entre corridas): cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Los que sobrevivieron se repitieron con los pasos agregados. |

---

## 1. Resultado

**47 de 50 detectados: 45 en la primera corrida y A05 y A06 con los pasos 2 y 3 de CP-1990 (respuestas 765 y 766).** N08, E02 y E03 quedan sin cubrir, por decisión del autor (respuesta 765).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| G01 | todo informe es de período | Detectado (CP-1984 a CP-1986, CP-1992, CP-1993) |
| G02 | sin anillo | Detectado (CP-1990, CP-1991, CP-1993) |
| M01 | la leyenda del anterior con el mes actual | Detectado (CP-1984) |
| M02 | el anterior en azul oscuro | Detectado (CP-1984, CP-1985) |
| M03 | primero el mes actual | Detectado (CP-1984 a CP-1986, CP-1992, CP-1993) |
| M04 | el resultado neto con las ganancias | Detectado (CP-1985, CP-1986) |
| M05 | las pérdidas sin título | Detectado (CP-1985) |
| M06 | las registradas con las exitosas | Detectado (CP-1984) |
| P01 | las reservas registradas en lugar de las exitosas | Detectado (CP-1987) |
| P02 | la línea del resultado neto con las ganancias | Detectado (CP-1988) |
| P03 | las pérdidas del período completas | Detectado (CP-1989) |
| P04 | el mes con cuatro letras | Detectado (CP-1987, CP-1988, CP-1993) |
| P05 | los meses del período sin el año | Detectado (CP-1987, CP-1988, CP-1993) |
| N01 | los millones con un decimal | Detectado (CP-1985, CP-1988, CP-1989) |
| N02 | en miles también en el mensual | Detectado (CP-1985, CP-1986, CP-1992, CP-1993) |
| N03 | los negativos sin signo | Detectado (CP-1986, CP-1988) |
| N04 | los miles con el signo $ | Detectado (CP-1989, CP-1993) |
| N05 | el redondeo trunca | Detectado (CP-1985, CP-1988, CP-1989) |
| N06 | sin el punto de miles | Detectado (CP-1985, CP-1986, CP-1992, CP-1993) |
| N07 | el punto decimal | Detectado (CP-1985, CP-1988 a CP-1991, CP-1993) |
| N08 | el millón exacto, completo | Sobrevivió: sin cubrir (respuesta 765) |
| E01 | el 0 de la escala con el signo $ | Detectado (CP-1984 a CP-1989, CP-1992) |
| E02 | la escala en millones siempre con un decimal | Sobrevivió: sin cubrir (respuesta 765) |
| E03 | la escala en miles sin decimales | Sobrevivió: sin cubrir (respuesta 765) |
| E04 | sin el intervalo de 2,5 | Detectado (CP-1985, CP-1988, CP-1989) |
| E05 | la quinta parte en lugar de la sexta | Detectado (CP-1985, CP-1988) |
| E06 | la escala no baja de 0 | Detectado (CP-1986, CP-1988) |
| E07 | todo en 0 con cuatro marcas | Detectado (CP-1992) |
| E08 | las cantidades con intervalos de menos de 1 | Detectado (CP-1987) |
| E09 | el tope de la escala redondeado para abajo | Detectado (CP-1984 a CP-1986, CP-1988, CP-1989) |
| E10 | sin la última marca | Detectado (CP-1984 a CP-1989, CP-1992) |
| D01 | la barra negativa no sale de la línea del 0 | Detectado (CP-1986) |
| D02 | el alto no es proporcional | Detectado (CP-1984 a CP-1987, CP-1989, CP-1992) |
| D03 | las cantidades como montos | Detectado (CP-1984, CP-1987, CP-1992) |
| D04 | los nombres de los grupos cortados | Detectado (CP-1984, CP-1985) |
| D05 | sin leyenda en las barras | Detectado (CP-1984, CP-1987, CP-1989) |
| D06 | sin la línea del 0 | Detectado (CP-1984 a CP-1989) |
| D07 | los textos sin escapar | Detectado (CP-1990) |
| D08 | la leyenda sin el orden de las series | Detectado (CP-1984, CP-1987 a CP-1989) |
| L01 | los puntos no proporcionales | Detectado (CP-1988) |
| L02 | los números de las líneas completos | Detectado (CP-1993) |
| L03 | las líneas del mismo color | Detectado (CP-1988) |
| A01 | hasta siete porciones | Detectado (CP-1991) |
| A02 | "Otras" sin la sexta categoría | Detectado (CP-1991) |
| A03 | los colores al revés | Detectado (CP-1990, CP-1991) |
| A04 | todas las porciones iguales | Detectado (CP-1990, CP-1991) |
| A05 | sin el arco grande | Sobrevivía; detectado con el paso 2 de CP-1990 |
| A06 | la vuelta entera sin dividir | Sobrevivía; detectado con el paso 3 de CP-1990 |
| A07 | el porcentaje sin decimales | Detectado (CP-1990, CP-1991, CP-1993) |
| A08 | sin categorías, un anillo vacío | Detectado (CP-1992) |

## 2. Observaciones

- **A05 y A06:** ninguna categoría de las pruebas pasaba de media vuelta y la única con el 100 % (CP-1993) solo se miraba en la leyenda. Con el paso 2 de CP-1990 (70 % y 30 %) y el paso 3 (una sola categoría) se detectan. Para A06 se ajustó el ayudante que mide los ángulos en la prueba: un arco que termina donde empieza no se dibuja (así lo define SVG) y mide 0.
- **N08, E02 y E03:** un monto de justo $ 1.000.000, la escala en millones enteros (&quot;$ 2 M&quot;) y la escala en miles con decimal (&quot;$ 2,5 mil&quot;). Las reglas los cubren (D-1074), pero ningún dato de prueba los toca; el autor decidió no agregar pasos (respuesta 765).
