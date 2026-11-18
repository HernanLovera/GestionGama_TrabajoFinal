# Pruebas — Fase roja 22 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de descuentos: opciones controladas en la base |
| **Pruebas** | `apps/descuentos/tests/test_models.py` (CP-592) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-329) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_20.md](Pruebas_FVerde_Descuentos_20.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la revisión de huecos del módulo de ventas se encontró que Django guarda los atributos con opciones como texto común, no como el enum del modelo relacional, y que las opciones solo se controlaban en la validación: escribiendo directamente en la base, se aceptaba cualquier texto. El autor decidió corregirlo también en inventario y descuentos (D-329).

## 2. Método

Las pruebas nuevas corrieron en el proyecto, que todavía no tiene las restricciones. Se ejecutó junto con la fase roja del otro módulo, a pedido del autor.

**Ejecución:** `pytest apps/descuentos/tests/test_models.py::TestOpcionesEnLaBase --create-db`.

## 3. Resultado

| Dato (casos de CP-592) | Cantidad |
|---|---|
| Casos ejecutados | 4 |
| Fallaron | 2 |
| Pasaron | 2 |

| Caso | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-592 paso 1 | `test_la_base_rechaza_un_estado_invalido[Pausado]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-592 paso 1 | `test_la_base_rechaza_un_estado_invalido[]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-592 paso 2 | `test_la_base_acepta_cada_estado[Activo]` | PASÓ | — |
| CP-592 paso 2 | `test_la_base_acepta_cada_estado[Inactivo]` | PASÓ | — |

**Interpretación.** Fallan los 2 casos de valores inválidos: la base acepta el dato (`DID NOT RAISE IntegrityError`) porque no tiene la restricción. Pasan los 2 de las opciones válidas, que la base ya acepta. Ninguna prueba falla por un error propio.

**Próximo paso:** la implementación (fase verde), a aprobar por el autor.
