# IMPL-187: el cálculo de los datos del informe

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos (cálculo de los datos) |
| **Tipo de cambio** | Paso 2 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11 y 21/11/2026): las respuestas 706 a 721 y 734 a 744, el documento (745), las pruebas con la corrección de los códigos de producto (746), la implementación con sus funciones internas (747) y las respuestas 748 y 749 de la mutación. Antes, el paso 2a en ventas (IMPL-186). |
| **Decisiones** | D-1059 a D-1069 ([PRUEBAS_informes_calculo.md](../pruebas/PRUEBAS_informes_calculo.md)) |
| **Pruebas** | CP-1972 a CP-1983 (`apps/informes/tests/test_calculo.py`) |

---

## 1. Qué se resolvió

- **`datos_del_informe(desde, hasta)`** en `apps/informes/servicios.py` (nuevo). Recibe el primer día del primer mes y el último día del último mes. Calcula los datos del informe sin guardar nada.
- **Mes por mes, en hora de Argentina:**
  - Una venta es exitosa en el mes en que se hizo, salvo que se anule ese mismo mes.
  - Una anulada cuenta en el mes de su anulación.
  - Una reserva cuenta en el mes de su finalización: la confirmada como exitosa, la anulada como anulada.
  - Registradas = exitosas + anuladas.
- **Los importes:**
  - Las fórmulas del modelo.
  - Una anulada de un mes anterior devuelve también lo que había sumado en su mes (ganancia − pérdida). La línea de anulaciones puede quedar negativa con la devolución de una venta bajo costo.
  - El total de varios meses suma los meses, con el margen sobre los totales.
  - Porcentajes con un decimal, redondeados a la mitad lejos del 0.
- **El período anterior** de igual cantidad de meses, y las variaciones:
  - En %, divididas por el anterior sin su signo.
  - El margen, en puntos porcentuales.
  - Si el anterior es 0 o no tiene margen, no hay variación.
- **Los productos vendidos** (solo las exitosas):
  - Una fila por producto (el paquete y el fraccionado, por separado), con el nombre de la última venta y la categoría de primer nivel.
  - La cantidad, con la marca de los medidos por peso.
  - Las ventas con descuento y el descuento promedio, desde el historial de descuentos.
  - Lo facturado, ordenado por facturado y por nombre.
  - El total de descuentos aplicados y su monto.
- **El ranking:** los 5 con mayor facturación y hasta 5 con menor facturación, sin repetir los de la otra lista.
- **La facturación por categoría** de primer nivel: los ítems (cada producto una vez por venta), lo facturado y la participación.
- **El período sin operaciones** y **las ventas y reservas que cuentan en el período**, para vincularlas al guardar el informe (paso 4).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/servicios.py` | Nuevo: `datos_del_informe` y sus funciones internas. |
| Pruebas | Nuevo: `apps/informes/tests/test_calculo.py`. |
| Documentos | Nuevo: [PRUEBAS_informes_calculo.md](../pruebas/PRUEBAS_informes_calculo.md), con D-1059 a D-1069 y CP-1972 a CP-1983. En `Extras/Cambios_pendientes_documentacion3.md`, cinco filas en la sección 1.12. |

## 3. Registros

- [Pruebas_FRoja_Informes_2.md](../pruebas/Pruebas_FRoja_Informes_2.md): las 12 pruebas no cargan (no existe `servicios.py`).
- [Pruebas_FVerde_Informes_2.md](../pruebas/Pruebas_FVerde_Informes_2.md): suite completa, 3843 pasan, 0 fallan y 1 omitida (CP-281). Después, el cambio de la mutación.
- [Pruebas_Mutacion_Informes_2.md](../pruebas/Pruebas_Mutacion_Informes_2.md): 43 de 44 detectados. C06 era equivalente y la condición se quitó.

## 4. Pendiente

- **Paso 3:** los gráficos SVG, con estos datos.
- **Paso 4:** la plantilla y el PDF. Ahí se resuelven el formato de los importes y cantidades (con su unidad), el aviso del período sin operaciones y el vínculo de las ventas y reservas al guardar el informe. También el código `cod_informe` que arma `siguiente_codigo` (pendiente de IMPL-185).
- **Paso 6:** el formulario del informe a pedido: MM/AAAA de inicio y de fin, al menos dos meses, sin meses futuros.
