# IMPL-162: la reserva pasiva, paso 2 — la venta común con unidades reservadas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de ventas, descuentos e inventario |
| **Tipo de cambio** | Paso 2 del plan de la reserva pasiva (D-928): decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/11/2026): las reglas (respuestas 312 a 315), los casos (316, 317), las pruebas (318), los nuevos resultados esperados de los casos de las reservas (319), la implementación (320), los casos agregados por la mutación (321) y dejar la caja blanca para más adelante |
| **Decisiones** | D-936 a D-938 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)), D-939 (descuentos), D-940 (inventario) |
| **Pruebas** | CP-1669 a CP-1680, nuevos; CP-950, CP-953, CP-964, CP-983 y CP-1008, con nuevos resultados esperados |
| **Documentación** | CU-76 (excepción 4), CU-126 |

---

## 1. Qué se resolvió

- **La venta usa lo disponible.** `Venta.armar` controla contra la cantidad en stock menos las unidades reservadas; así lo respetan la pantalla de la venta, el registro y la orden de Mercado Pago. El mensaje nombra lo reservado: "No hay stock suficiente: hay 8 disponibles para vender y 2 en reserva." (en kilos solo en un fraccionado por peso). Sin unidades reservadas, el de siempre.
- **Armar cancela antes las reservas vencidas**, como vence las órdenes de Mercado Pago.
- **El reparto del descuento por expiración** alcanza solo a lo no reservado de cada lote.
- **Descontar los lotes** saltea lo reservado de cada lote por las reservas con descuento por expiración: una venta ya no termina un lote reservado ni cancela su reserva. Las reservas por plazo no ocupan lotes: salen del lote no reservado que vence primero.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `Venta.armar`: cancela las vencidas, controla el disponible y el mensaje. |
| `apps/descuentos/servicios.py` | `repartir_en_descuentos`: resta lo reservado de cada lote. |
| `apps/inventario/models.py` | `descontar_lotes`: saltea lo reservado de cada lote. |
| `apps/ventas/tests/test_reserva_pasiva.py` | Nuevo: CP-1669 a CP-1680. |
| `apps/ventas/tests/test_cancelacion_automatica.py`, `test_cobro_reserva.py`, `test_confirmar_reserva.py` | Los nuevos resultados esperados de CP-950, CP-953, CP-964, CP-983 y CP-1008. |
| Documentos de pruebas de ventas, descuentos e inventario | D-936 a D-940, las secciones 26 (ventas), 33 (descuentos) y 29 (inventario), los casos que cambian y las tablas. |

Sin migraciones.

## 3. Registros

- [Pruebas_FRoja_Ventas_41.md](../pruebas/Pruebas_FRoja_Ventas_41.md): 9 de las 10 pruebas nuevas fallan; CP-1677 paso 3 pasa (ya era así).
- [Pruebas_FVerde_Ventas_35.md](../pruebas/Pruebas_FVerde_Ventas_35.md): la suite completa, 3312 pasan y falla solo CP-952 (paso 3).
- [Pruebas_Mutacion_Ventas_36.md](../pruebas/Pruebas_Mutacion_Ventas_36.md): los 10 mutantes, detectados (3 con los casos agregados).

## 4. Pendiente

- **CP-952** se corrige en el paso 3 (fraccionar no puede usar lo reservado).
- **La caja blanca** de los pasos 1 y 2 (cobertura y caminos) quedó para más adelante, por decisión del autor: la medición con toda la suite tarda demasiado.
