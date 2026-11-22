# Pruebas — Mutación 4 — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Alcance** | El PDF del informe y su registro (D-1081 a D-1088) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_pdf.py` (CP-1994 a CP-2002) |
| **Ejecución anterior** | [Pruebas_Mutacion_Informes_3.md](Pruebas_Mutacion_Informes_3.md) |
| **Implementación** | [IMPL-189](../implementaciones/IMPL-189_pdf_del_informe.md) |
| **Método** | 40 mutantes sobre `InformeVenta.generar`, `siguiente_codigo`, `apps/informes/pdf.py` y la plantilla, en una copia del proyecto igual a él (con su propia base de pruebas, reusada entre corridas): cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Los que sobrevivieron se repitieron con las comprobaciones agregadas. |

---

## 1. Resultado

**38 de 40 detectados: 36 en la primera corrida y N02 y N09 con las comprobaciones de CP-2002 y CP-2000 (respuestas 779 y 780).** N06 y N12 quedan sin cubrir, por decisión del autor (respuesta 779).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| G01 | el automático con usuario | Detectado (CP-1994) |
| G02 | sin vincular las ventas | Detectado (CP-1994, CP-1995) |
| G03 | sin vincular las reservas | Detectado (CP-1994) |
| G04 | el archivo con otro nombre | Detectado (CP-1994, CP-1995) |
| G05 | el período mal guardado | Detectado (CP-1994, CP-1995) |
| G06 | el código siempre INF-00000001 | Detectado (CP-1995) |
| C01 | `siguiente_codigo` ignora el campo | Detectado (CP-1994 a CP-1996) |
| E01 | el pie del automático con usuario | Detectado (CP-1997) |
| E02 | el pie sin el apellido | Detectado (CP-1998) |
| E03 | la fecha del pie en UTC | Detectado (CP-1997, CP-1998) |
| E04 | el mismo título para los dos | Detectado (CP-1998) |
| E05 | el período anterior sin su fin | Detectado (CP-1998) |
| E06 | sin la línea de relleno | Detectado (CP-1997) |
| E07 | sin el logo | Detectado (CP-1997) |
| E08 | sin el contador de páginas | Detectado (CP-1997) |
| N01 | los montos sin centavos | Detectado (CP-1999 a CP-2002) |
| N02 | los montos negativos sin signo | Sobrevivía; detectado con CP-2002 |
| N03 | sin margen escribe 0 | Detectado (CP-2001, CP-2002) |
| N04 | la variación positiva sin el signo + | Detectado (CP-1999) |
| N05 | la variación negativa sin el signo | Detectado (CP-1999) |
| N06 | la variación en 0 con el signo + | Sobrevivió: sin cubrir (respuesta 779) |
| N07 | sin variación escribe 0 | Detectado (CP-1999) |
| N08 | la variación del margen en % | Detectado (CP-1999) |
| N09 | el de período contra el mes anterior | Sobrevivía; detectado con CP-2000 |
| N10 | el peso sin kg | Detectado (CP-2001) |
| N11 | las unidades con decimales | Detectado (CP-2001) |
| N12 | el peso con ceros sobrantes | Sobrevivió: sin cubrir (respuesta 779) |
| S01 | la facturación del comparativo con las ganancias | Detectado (CP-1999) |
| S02 | las reservas exitosas con las ventas | Detectado (CP-1999) |
| S03 | el comparativo del período de a 7 meses | Detectado (CP-2000) |
| S04 | el total en todas las tablas | Detectado (CP-2000) |
| S05 | el ranking sin el puesto | Detectado (CP-2001) |
| S06 | la fila TOTAL de productos sin las ventas con descuento | Detectado (CP-2001) |
| S07 | el total de ítems de categorías mal sumado | Detectado (CP-2001) |
| S08 | sin el aviso de sin operaciones | Detectado (CP-2002) |
| S09 | la menor facturación vacía sin aviso | Detectado (CP-2001) |
| S10 | los descuentos otorgados sin el monto | Detectado (CP-2001) |
| S11 | sin el gráfico de categorías | Detectado (CP-2001) |
| S12 | las secciones del período con los números del mensual | Detectado (CP-2000) |
| S13 | los nombres sin escapar | Detectado (CP-2001) |

## 2. Observaciones

- **N02 y N09:** las pruebas buscaban "$ 3.000,00" (que también está dentro de "−$ 3.000,00") y ninguna miraba el texto de las variaciones del de período. CP-2002 busca ahora el recuadro "Resultado neto −$ 3.000,00" y CP-2000 el de "Facturación total … vs. período anterior".
- **N06 y N12:** una variación en 0 escrita con "+" y un peso con ceros sobrantes. Las reglas los cubren (D-1083), pero ninguna prueba los distingue; el autor decidió no agregar comprobaciones (respuesta 779).
