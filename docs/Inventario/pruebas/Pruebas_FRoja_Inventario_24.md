# Pruebas — Fase roja 24 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (modelo): el código identificador solo admite letras mayúsculas y dígitos (D-104) |
| **Pruebas** | `apps/inventario/tests/test_models.py`: CP-39 y CP-58 (ajustados), 17 casos |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_24.md](Pruebas_FVerde_Inventario_24.md) |
| **Cambios en el proyecto** | Con la aprobación del autor: CP-39 y CP-58 rechazan además los códigos con minúsculas, se agregó la decisión D-104 y el cambio pendiente en CU-01 (sección 8 del documento). |

Este documento incluye **solo las pruebas ajustadas**.

---

## 1. Por qué se ajustaron

Al planificar el alta de productos en la pantalla, el autor decidió que el usuario puede escribir el código en minúsculas, pero que el formulario lo convierta a mayúsculas, y que el **modelo no acepte** un código con minúsculas ni con caracteres que no sean letras o dígitos (D-104). Hasta ahora el modelo aceptaba minúsculas ("a1" era un caso válido de CP-39).

## 2. Ejecución

En el proyecto, contra el modelo actual: `pytest apps/inventario/tests/test_models.py -k "test_formato_del_codigo" --create-db`.

| Dato | Valor |
|---|---|
| Casos ejecutados | **17** (CP-39 y CP-58) |
| Fallaron | **4**: los códigos con minúsculas, que el modelo todavía acepta |
| Pasaron | **13**: los casos que no cambian de resultado (los válidos en mayúsculas y los rechazos por espacios, guiones, símbolos o vacío) |

## 3. Resultado por caso

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-39 | `test_formato_del_codigo[ TOR001-False]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[-False]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[7791234567890-True]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[A1-True]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[TOR 001-False]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[TOR#01-False]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[TOR-001-False]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[TOR.01-False]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[TOR001-F-False]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[TOR001-True]` | PASÓ | — |
| CP-39 | `test_formato_del_codigo[Tor001-False]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-39 | `test_formato_del_codigo[a1-False]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-39 | `test_formato_del_codigo[tor001-False]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV 001F]` | PASÓ | — |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV#1]` | PASÓ | — |
| CP-58 | `test_formato_del_codigo_del_fraccionado[CLV-001F]` | PASÓ | — |
| CP-58 | `test_formato_del_codigo_del_fraccionado[clv001f]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |

## 4. Análisis

Los 4 casos fallan con `DID NOT RAISE`: el modelo registra el producto con el código en minúsculas en lugar de rechazarlo. Es exactamente la regla nueva. Los casos que pasan ya estaban cubiertos por la regla anterior, y el caso "A1" verifica que una letra mayúscula siga siendo válida.

**Próximo paso:** implementar D-104 en el modelo (con la aprobación del autor) y registrar `Pruebas_FVerde_Inventario_25.md`.
