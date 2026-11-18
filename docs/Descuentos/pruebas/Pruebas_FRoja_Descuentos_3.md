# Pruebas — Fase roja 3 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 1, modelo. Casos que la [verificación por mutación 1](Pruebas_Mutacion_Descuentos_1.md) mostró sin cubrir |
| **Pruebas** | `apps/descuentos/tests/test_models.py`: CP-328 ampliado y un caso nuevo de CP-332; `conftest.py` (el fixture `avisos_de_inventario` entrega los simuladores) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_1.md](Pruebas_FVerde_Descuentos_1.md) |
| **Cambios en el proyecto** | Con la aprobación del autor: CP-328 verifica que, al quitar lotes vencidos, inventario no le avisa a descuentos que descuente esas unidades de los lotes (DEP-07d); CP-332 suma el descuento por expiración dado de baja. El estado inicial se reprodujo en una copia. |

---

## 1. Método

Las reglas ya estaban implementadas. Para ver los casos fallar como al empezar con TDD, en una copia se rompieron con las mismas mutaciones que no se detectaban: M62 (las unidades vencidas se vuelven a descontar de los lotes) y M91 (un descuento por expiración dado de baja cuenta para el porcentaje vigente).

**Ejecución** (en la copia): `pytest apps/descuentos/tests/test_models.py -k "test_quitar_lotes_vencidos or test_plazo_inactivo_o_dado_de_baja or test_expiracion_dado_de_baja" --no-migrations --create-db`.

## 2. Resultado

| CP | Caso | Caso nuevo | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-332 | `test_expiracion_dado_de_baja` | nuevo | FALLÓ | `assert 25 == 0` |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[dado_de_baja]` | ya existía | PASÓ | — |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[inactivo]` | ya existía | PASÓ | — |
| CP-328 | `test_quitar_lotes_vencidos` | nuevo | FALLÓ | `AssertionError: Expected 'descontar_unidades_de_lotes' to not have been called. Called 1 times.` |

Los dos casos nuevos o ampliados **fallan por su regla**; los que ya existían siguen pasando.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_2.md`).
