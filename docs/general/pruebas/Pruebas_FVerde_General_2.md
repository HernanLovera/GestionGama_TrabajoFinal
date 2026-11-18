# Pruebas — Fase verde 2 (TDD) — General

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Token CSRF de los pedidos de HTMX (D-249) |
| **Pruebas** | Todas las del proyecto; detalle de CP-473 a CP-475 |
| **Ejecución anterior** | [Pruebas_FRoja_General_2.md](Pruebas_FRoja_General_2.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-069). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1121** |
| Pasaron (`.`) | **1111** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **10** |

## 2. Casos del token CSRF

| CP | Caso | Resultado |
|---|---|---|
| CP-473 | `test_la_pagina_declara_el_token_una_sola_vez` | PASÓ |
| CP-474 | `test_un_boton_fuera_de_un_formulario_se_acepta_con_el_token` | PASÓ |
| CP-475 | `test_sin_el_token_el_pedido_se_rechaza` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 2 pasan. El resto del proyecto no cambió.
