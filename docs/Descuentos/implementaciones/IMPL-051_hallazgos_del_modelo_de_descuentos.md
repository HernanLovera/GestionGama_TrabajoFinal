# IMPL-051: hallazgos de la verificación por mutación del modelo de descuentos

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos (modelo) |
| **Tipo de cambio** | Pruebas ampliadas, fase roja (en una copia), fase verde y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/10/2026) |
| **Pruebas** | CP-328 (ampliado) y CP-332 (un caso nuevo) |
| **Documentación** | RNF-04, RNF-05; DEP-07d; D-77, D-162, D-163, D-165 |

---

## 1. Qué se resolvió

La [verificación por mutación 1](../pruebas/Pruebas_Mutacion_Descuentos_1.md) del modelo (IMPL-050) dejó tres hallazgos. El autor decidió:

| Hallazgo | Decisión |
|---|---|
| M43 y M91: un descuento por expiración dado de baja no debe contar para el porcentaje vigente | Agregar el caso a CP-332. |
| M62: al quitar los lotes vencidos, sus unidades ya salieron de los lotes, así que inventario no debe avisarle a descuentos que las descuente otra vez (DEP-07d) | CP-328 verifica que no se avisa; el fixture `avisos_de_inventario` entrega los simuladores para poder consultarlos. |
| CP-308: validación duplicada | Se acepta como equivalente. |

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | Aprobadas por el autor; el documento actualiza CP-328 y CP-332. | [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md) |
| Fase roja | En una copia con M62 y M91 aplicadas: **los dos casos fallan**; los que ya existían siguen pasando. | [Pruebas_FRoja_Descuentos_3.md](../pruebas/Pruebas_FRoja_Descuentos_3.md) |
| Fase verde | Sin cambios en la implementación: **820 pasan, 0 fallan, 15 omitidas.** | [Pruebas_FVerde_Descuentos_2.md](../pruebas/Pruebas_FVerde_Descuentos_2.md) |
| Mutación | M62 y M91 ahora se detectan. | [Pruebas_Mutacion_Descuentos_2.md](../pruebas/Pruebas_Mutacion_Descuentos_2.md) |

## 3. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/descuentos/tests/conftest.py` | `avisos_de_inventario` entrega los tres simuladores. |
| `apps/descuentos/tests/test_models.py` | CP-328 verifica que no se avisa a descuentos; CP-332 suma `test_expiracion_dado_de_baja`. |

## 4. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md) se completaron a partir de la fase verde 2: los 56 CP, aprobados.

## 5. Próximo paso

El paso 2 del plan: los puntos de contacto que usan solo el modelo (DEP-04, DEP-07c, DEP-07d, DEP-10).
