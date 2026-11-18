# Pruebas — Fase verde 1 (TDD) — General

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Sesión del usuario (D-245 a D-247) |
| **Pruebas** | Todas las del proyecto; detalle de CP-467 a CP-471 |
| **Ejecución anterior** | [Pruebas_FRoja_General_1.md](Pruebas_FRoja_General_1.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-066). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1077** |
| Pasaron (`.`) | **1067** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **10** |

## 2. Casos de la sesión

| CP | Caso | Resultado |
|---|---|---|
| CP-467 | `test_la_sesion_dura_dos_horas_sin_actividad` | PASÓ |
| CP-468 | `test_un_pedido_de_htmx_lleva_la_pagina_al_inicio_de_sesion[descuentos:agregar_expiracion-get]` | PASÓ |
| CP-468 | `test_un_pedido_de_htmx_lleva_la_pagina_al_inicio_de_sesion[descuentos:aplicar_expiracion-post]` | PASÓ |
| CP-469 | `test_con_sesion_los_pedidos_de_htmx_no_cambian` | PASÓ |
| CP-469 | `test_un_pedido_normal_sigue_redirigiendo` | PASÓ |
| CP-470 | `test_el_inicio_de_sesion_avisa_que_la_sesion_vencio` | PASÓ |
| CP-470 | `test_sin_la_marca_no_hay_aviso` | PASÓ |
| CP-471 | `test_despues_de_iniciar_sesion_va_al_inventario` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 1 pasan. El resto del proyecto no cambió.
