# Pruebas — Mutación 7 — General

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Alcance** | Los comandos `poblar_clientes` y `poblar_ventas` (D-1090 a D-1097) |
| **Pruebas** | Para cada mutante, solo las pruebas de la regla que cambia (CP-2003 a CP-2010): cada prueba de `poblar_ventas` carga el inventario y tarda alrededor de un minuto |
| **Ejecución anterior** | [Pruebas_Mutacion_General_6.md](Pruebas_Mutacion_General_6.md) |
| **Implementación** | [IMPL-190](../implementaciones/IMPL-190_datos_de_ventas.md) |
| **Método** | 36 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas, reusada entre corridas): cada uno cambia una regla, se corren sus pruebas y se restaura el archivo. |

---

## 1. Resultado

**34 de 36 detectados.** V06 y S05 quedan sin cubrir, por decisión del autor (respuesta 796).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| C01 | los clientes se repiten | Detectado (CP-2003) |
| C02 | un solo cliente | Detectado (CP-2003) |
| R01 | sin el control del gerente | Detectado (CP-2004) |
| R02 | los productos dados de baja cuentan | Detectado (CP-2004) |
| R03 | sin el control de los clientes | Detectado (CP-2004) |
| R04 | sin el aviso de ventas cargadas | Detectado (CP-2010) |
| V01 | 49 ventas por mes | Detectado (CP-2005) |
| V02 | noviembre hasta el 21 | Detectado (CP-2005) |
| V03 | también los domingos | Detectado (CP-2005) |
| V04 | hasta las 20:59 | Detectado (CP-2005) |
| V05 | hasta 11 unidades | Detectado (CP-2005) |
| V06 | el peso de a 0,25 kg | Sobrevivió: sin cubrir (respuesta 796) |
| V07 | siempre en efectivo | Detectado (CP-2005) |
| V08 | sin semilla | Detectado (CP-2010) |
| V09 | más de 5 renglones | Detectado (CP-2005) |
| D01 | el descuento de menor porcentaje | Detectado (CP-2006) |
| D02 | sin descuentos en las ventas | Detectado (CP-2006) |
| L01 | la liquidación al 40 % | Detectado (CP-2007) |
| L02 | la liquidación queda activa | Detectado (CP-2007) |
| L03 | la liquidación con otro renglón | Detectado (CP-2007) |
| L04 | los productos de la liquidación se venden sin ella | Detectado (CP-2007) |
| L05 | las reservas con la liquidación | Detectado (CP-2007) |
| A01 | se anula el 6 % | Detectado (CP-2008) |
| A02 | todas por devolución | Detectado (CP-2008) |
| A03 | la pérdida por anulación sin la pérdida | Detectado (CP-2008) |
| A04 | la nota en todas | Detectado (CP-2008) |
| A05 | hasta 12 días después | Detectado (CP-2008) |
| A06 | la anulación el domingo | Detectado (CP-2008) |
| S01 | todas confirmadas | Detectado (CP-2009) |
| S02 | vencida a las 49 horas | Detectado (CP-2009) |
| S03 | las reservas sin descuento | Detectado (CP-2009) |
| S04 | hasta 4 renglones por reserva | Detectado (CP-2009) |
| S05 | la confirmación después del 20/11 | Sobrevivió: sin cubrir (respuesta 796) |
| B01 | sin borrar los informes | Detectado (CP-2010) |
| B02 | sin borrar los archivos | Detectado (CP-2010) |
| B03 | borra también los clientes | Detectado (CP-2010) |

## 2. Observaciones

- **V06:** las pruebas cargan los primeros 150 artículos del catálogo y el primero que se vende por peso es el 265 (&quot;Clavos y grapas&quot;): en los datos de prueba no hay productos por peso.
- **S05:** con la semilla fija, ninguna reserva cae tan cerca del 20/11 como para pasarse del límite; con el catálogo completo podría pasar, y el control está en el código.
- El autor decidió no agregar datos (cargar 300 artículos haría cada prueba casi el doble de larga); los dos se pueden ver en la base real después del repoblado.
