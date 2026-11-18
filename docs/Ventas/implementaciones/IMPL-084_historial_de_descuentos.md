# IMPL-084: historial de descuentos

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas (modelo) |
| **Tipo de cambio** | Paso 3 del plan del módulo: pruebas nuevas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026): decisiones, pruebas, implementación y el caso agregado después de la mutación |
| **Decisiones** | D-343 a D-345 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); completan D-298 |
| **Pruebas** | CP-637 a CP-644 (sección 11) |
| **Documentación** | CU-100; RNF-05; CU-76 paso 11 |

---

## 1. Qué se resolvió

Al registrar una venta se registra el historial de descuentos (CU-100): una entrada por cada item con descuento, con el descuento, la venta y la copia de los datos del descuento (nombre, tipo y porcentaje) y del producto (nombre, código y cantidad vendida), con la fecha y hora de la venta. Se registra en la misma transacción que la venta: si falla, la venta no se registra.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-343 | `HistorialDescuento.registrar_entrada_desc(venta, items)`, método de clase llamado desde `Venta.registrar` en su transacción; fecha y hora de la venta. Que la entrada coincida con su item lo garantiza `registrar`. |
| D-344 | El historial no depende de la anulación: las entradas quedan aunque la venta se anule. |
| D-345 | Si el descuento cambia de nombre entre que se arma y se registra la venta, la venta se registra igual y la entrada guarda el último nombre. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 7 de 8 fallan por la falta del historial; CP-643 paso 1 pasaba porque no se registraba ninguna entrada. Se repitió al pasar el método de `Descuento` a `HistorialDescuento` (corrección del autor), con el mismo resultado. | [Pruebas_FRoja_Ventas_8.md](../pruebas/Pruebas_FRoja_Ventas_8.md) |
| Implementación | Verificada en una copia (1644 pasan) y aprobada. | — |
| Fase verde | **1644 pasan, 0 fallan, 7 omitidas.** | [Pruebas_FVerde_Ventas_5.md](../pruebas/Pruebas_FVerde_Ventas_5.md) |
| Mutación | 10 de 13; sobrevive H12 (renombrar el descuento antes de confirmar, sin prueba) y dos equivalentes. | [Pruebas_Mutacion_Ventas_5.md](../pruebas/Pruebas_Mutacion_Ventas_5.md) |
| Fase roja de CP-644 | Pasa con el código correcto y falla con H12. | [Pruebas_FRoja_Ventas_9.md](../pruebas/Pruebas_FRoja_Ventas_9.md) |
| Fase verde | **1645 pasan, 0 fallan, 7 omitidas.** | [Pruebas_FVerde_Ventas_6.md](../pruebas/Pruebas_FVerde_Ventas_6.md) |
| Mutación | **11 de 13**; las 2 que sobreviven son equivalentes. | [Pruebas_Mutacion_Ventas_6.md](../pruebas/Pruebas_Mutacion_Ventas_6.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `HistorialDescuento.registrar_entrada_desc(venta, items)`: por cada item con descuento crea la entrada (tipo "Expiración" si es un descuento por expiración, "Plazo" si no), la valida y la guarda. `Venta.registrar` la llama con los items armados de nuevo, después de guardarlos; se actualizó su descripción. |
| Pruebas | `apps/ventas/tests/test_registro.py`: clase nueva `TestHistorialDeDescuentos` (sección 11). |

Sin cambios en la base de datos: no hay migraciones (la tabla existe desde el paso 1).

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1645 pasan, 0 fallan, 7 omitidas.** |
| Base real | No aplica: no hay migraciones. |
| Verificación manual | No aplica todavía: la venta se registra desde la pantalla del paso 7. |
