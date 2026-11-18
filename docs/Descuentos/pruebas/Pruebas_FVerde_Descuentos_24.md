# Pruebas — Fase verde 24 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes por fecha |
| **Pruebas** | Todas las del proyecto; detalle de CP-314, CP-603 y CP-805 a CP-809 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_25.md](Pruebas_FRoja_Descuentos_25.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026): `asociar_lotes` compara por fecha, conserva los lotes que no cambian y rechaza las fechas repetidas, y `Lote` tiene la restricción `lote_fecha_unica_por_descuento` (`apps/descuentos/models.py` y la migración nueva `0005_lote_fecha_unica.py`). La base real se migró con la autorización del autor. Se ajustó el paso 2 de CP-603, también aprobado (sección 3). |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1986** |
| Pasaron (`.`) | **1980** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan (black solo dio formato a la migración y partió una línea larga de las pruebas). Cobertura de `apps/descuentos/models.py`: 99 % (la línea sin ejecutar no es de este cambio).

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-805 a CP-809 (sección 27) | 8 | PASARON |
| CP-314 (título nuevo) | 1 | PASÓ |
| CP-603 (paso 2 ajustado) | 1 | PASÓ |

**Interpretación.** Los casos nuevos pasan: CP-805, CP-806 y CP-807 fallaban en la fase roja, y CP-808 y CP-809, que verifican lo que la carga tenía que conservar, siguen pasando. El resto del proyecto sigue pasando: antes eran 1972; se suman las 8 pruebas de la sección 27. Las 6 omitidas son las mismas de las ejecuciones anteriores.

## 3. Ajuste de CP-603

Al correr la suite completa en la copia, falló el paso 2 de CP-603 (&quot;Descuento por expiración que no se aplica&quot;): pedía cambiar el lote A para que venciera el mismo día que el lote B, y la carga ahora rechaza dos lotes con la misma fecha (D-410, D-412). El sistema hacía lo correcto: lo que dejó de ser posible era la precondición del paso.
- **El paso 2 ahora dice:** con los lotes reemplazados por uno solo de 30 unidades que vence el 27/11/2026, repartir 10 unidades de LAT004. Verifica lo mismo: si ningún lote vence dentro de la anticipación, el descuento no se aplica. Lo esperado no cambia.
- La prueba (`test_servicios.py`) carga ese único lote.

## 4. La base real

Con la autorización del autor (07/11/2026):
1. **Control previo:** la base tenía 7 lotes y ningún descuento con dos lotes de la misma fecha, así que la restricción se podía agregar.
2. **Respaldo:** `GamaGestion/respaldos/gamagestion_antes_lote_fecha_unica_20261107.dump` (`pg_dump`, 37 tablas con datos).
3. **Migración:** `manage.py migrate descuentos` aplicó `0005_lote_fecha_unica`. No se modificó ningún dato.
