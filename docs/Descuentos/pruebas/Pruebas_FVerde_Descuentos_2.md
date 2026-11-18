# Pruebas — Fase verde 2 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 1, modelo. Casos agregados por la verificación por mutación 1 |
| **Pruebas** | Todas las del proyecto; detalle de CP-328 y CP-332 |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_3.md](Pruebas_FRoja_Descuentos_3.md) |
| **Cambio previo a esta ejecución** | Ninguno en la implementación: las reglas ya estaban implementadas (IMPL-050). Solo se ampliaron las pruebas (IMPL-051). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **835** |
| Pasaron (`.`) | **820** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **15** |

## 2. Resultado de los casos agregados

| CP | Prueba | Código | Resultado |
|---|---|---|---|
| CP-328 | `test_quitar_lotes_vencidos` | `.` | PASÓ |
| CP-332 | `test_expiracion_dado_de_baja` | `.` | PASÓ |

**Interpretación.** Los casos, que fallaban en la copia de la fase roja 3, pasan con la implementación del modelo. El resto no cambió.
