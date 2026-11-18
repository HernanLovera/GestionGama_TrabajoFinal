# IMPL-085: anular la venta

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas (modelo) |
| **Tipo de cambio** | Paso 4 del plan del módulo: pruebas nuevas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026): decisiones, pruebas, implementación y el caso agregado después de la mutación |
| **Decisiones** | D-346 a D-348 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); aplica D-295, D-304 a D-307, D-319, D-325 y D-344 |
| **Pruebas** | CP-645 a CP-654 (sección 12) |
| **Documentación** | CU-77; CO-87, CO-88; RF-13 |

---

## 1. Qué se resolvió

La operación del modelo que anula una venta (CU-77), que usará la pantalla del paso 9:

- Solo se anula una venta "Exitosa", hasta el día hábil 30 inclusive (de lunes a sábado), contando desde el día siguiente a la fecha local de la venta.
- Con "Devolución", la ganancia y la pérdida quedan en 0; con "Mercadería defectuosa" u "Otro", la ganancia queda en 0 y la pérdida pasa a ser el costo.
- El stock, los lotes, los items y el historial de descuentos no cambian.
- La venta se bloquea y se vuelve a leer: dos anulaciones simultáneas no se pisan.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-346 | `venta.anular(razon_anulacion, notas_anulacion, fecha)`: notas vacías nulas; errores generales El plazo de anulación se encuentra vencido. y La venta ya está anulada.; la razón y las notas, en su dato. Si algo falla, la venta no cambia. |
| D-347 | La anulación bloquea la venta (`select_for_update`) y la vuelve a leer antes de controlarla. |
| D-348 | La venta no guarda quién la anuló: lo registra la auditoría. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Los 19 casos nuevos fallan (`anular` no existe); los 60 anteriores del archivo pasan. | [Pruebas_FRoja_Ventas_10.md](../pruebas/Pruebas_FRoja_Ventas_10.md) |
| Implementación | Verificada en una copia (1664 pasan) y aprobada. | — |
| Fase verde | **1664 pasan, 0 fallan, 7 omitidas.** | [Pruebas_FVerde_Ventas_7.md](../pruebas/Pruebas_FVerde_Ventas_7.md) |
| Mutación | 15 de 16; sobrevive A15 (la venta en memoria no volvía a sus datos al fallar, sin prueba). | [Pruebas_Mutacion_Ventas_7.md](../pruebas/Pruebas_Mutacion_Ventas_7.md) |
| Fase roja de CP-654 | Pasa con el código correcto; con A15 fallan los rechazos por la razón y por las notas. | [Pruebas_FRoja_Ventas_11.md](../pruebas/Pruebas_FRoja_Ventas_11.md) |
| Fase verde | **1669 pasan, 0 fallan, 7 omitidas.** | [Pruebas_FVerde_Ventas_8.md](../pruebas/Pruebas_FVerde_Ventas_8.md) |
| Mutación | **16 de 16 detectadas.** | [Pruebas_Mutacion_Ventas_8.md](../pruebas/Pruebas_Mutacion_Ventas_8.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `Venta.anular(razon_anulacion, notas_anulacion, fecha=None)`: en una transacción bloquea la venta y la vuelve a leer; controla que no esté anulada y el plazo (cuenta los días de lunes a sábado desde la fecha local de la venta); deja el estado, la razón, las notas, la ganancia y la pérdida; valida y guarda. Si se rechaza, la venta vuelve a sus datos de la base. Importa `timedelta`. |
| Pruebas | `apps/ventas/tests/test_registro.py`: clase nueva `TestAnularLaVenta` (sección 12). |
| Documentación | D-346 a D-348 y la sección 12. Se corrigió además el punto que faltaba en varias precondiciones ("sobre TOR001 Existe"). |

Sin cambios en la base de datos: no hay migraciones.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1669 pasan, 0 fallan, 7 omitidas.** |
| Base real | No aplica: no hay migraciones. |
| Verificación manual | No aplica todavía: la anulación se hace desde la pantalla del paso 9. |
