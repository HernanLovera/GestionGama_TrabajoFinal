# Pruebas — Fase roja 29 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 5, umbral mínimo. Caso límite que la [verificación por mutación 11](Pruebas_Mutacion_Inventario_11.md) mostró sin cubrir |
| **Pruebas** | `apps/inventario/tests/test_vistas_umbral.py`: CP-224 ampliado con el umbral igual al stock |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 13) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_29.md](Pruebas_FVerde_Inventario_29.md) |
| **Cambios en el proyecto** | Con la aprobación del autor, CP-224 suma el umbral 40 con stock 40 (el límite: igual al umbral todavía es "Stock ideal", D-11, y no se pregunta por la reposición). El estado inicial se reprodujo en una copia. |

---

## 1. Método

La regla ya estaba implementada (paso 5). Para ver el caso nuevo fallar como al empezar con TDD, en una copia se rompió con la misma mutación que no se detectaba en la verificación 11 (M27: preguntar también cuando el stock queda igual al umbral). Igual que en las fases rojas 21 y 26.

**Ejecución** (en la copia, base de prueba `test_gamagestion_roja29`): `pytest apps/inventario/tests/test_vistas_umbral.py -k test_confirmar_sin_quedar_por_debajo_del_umbral --no-migrations --create-db`.

## 2. Resultado

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral[30]` | PASÓ | — |
| CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral[40]` | FALLÓ | `assert None == 'true'` |

El caso nuevo (umbral 40) **falla por su regla**: con la regla rota, la pantalla pregunta por la reposición en lugar de recargar. El caso que ya existía (umbral 30) sigue pasando: su regla no se tocó.

**Próximo paso:** la regla ya está implementada, así que la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Inventario_30.md`).
