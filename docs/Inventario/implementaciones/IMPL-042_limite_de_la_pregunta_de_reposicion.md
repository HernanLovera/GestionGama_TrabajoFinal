# IMPL-042: caso límite de la pregunta por la reposición (umbral mínimo)

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas) |
| **Tipo de cambio** | Prueba ampliada, fase roja (en una copia), fase verde y verificación por mutación |
| **Aprobado por** | Autor del proyecto (18/10/2026): agregar el caso, prueba y documento |
| **Pruebas** | CP-224 (un caso nuevo) |
| **Documentación** | CU-26 paso 6; D-11 |

---

## 1. Qué se resolvió

La [verificación por mutación 11](../pruebas/Pruebas_Mutacion_Inventario_11.md) del umbral mínimo (IMPL-041) mostró que ningún caso probaba el límite de la pregunta por la reposición: CU-26 pregunta solo si el stock "quedó por debajo" del umbral nuevo, y con el stock igual al umbral el estado es "Stock ideal" (D-11), así que no debe preguntar. El autor pidió agregarlo.

No hizo falta un caso nuevo: CP-224 ("Confirmar sin quedar por debajo del umbral") se amplió con el umbral 40 sobre un stock de 40, además del umbral 30 que ya tenía.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Prueba | Aprobada por el autor; el documento actualiza CP-224 (descripción, pasos, tipo de prueba y la referencia a D-11). | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En una copia, con la regla rota (preguntar también con el stock igual al umbral): **el caso nuevo falla**; el que ya existía sigue pasando. | [Pruebas_FRoja_Inventario_29.md](../pruebas/Pruebas_FRoja_Inventario_29.md) |
| Fase verde | Sin cambios en la implementación: **588 pasan, 0 fallan, 13 omitidas.** | [Pruebas_FVerde_Inventario_30.md](../pruebas/Pruebas_FVerde_Inventario_30.md) |
| Mutación | M27 ahora se detecta. Con la verificación 11, las 36 mutaciones del paso 5 quedan detectadas. | [Pruebas_Mutacion_Inventario_12.md](../pruebas/Pruebas_Mutacion_Inventario_12.md) |

## 3. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/tests/test_vistas_umbral.py` | CP-224 parametrizado con los umbrales 30 y 40. |

## 4. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 30: 222 aprobados y 10 pendientes (integraciones con módulos todavía no implementados).

## 5. Próximo paso

Paso 6: la fórmula de cálculo (CU-23 y CU-24), con el acuerdo del autor.
