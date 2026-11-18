# Pruebas — Fase roja 1 (TDD) — General

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Sesión del usuario: duración (D-245), pedidos de HTMX sin sesión (D-246) y destino después de iniciar sesión (D-247) |
| **Pruebas** | `apps/comun/tests/test_sesion.py` (CP-467 a CP-471) |
| **Documento de pruebas** | [PRUEBAS_general.md](PRUEBAS_general.md) (sección 1) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

El código queda como estaba: la sesión dura dos semanas (el valor por defecto de Django) y solo se renueva cuando cambia; un pedido de HTMX sin sesión recibe la redirección normal; la pantalla de inicio de sesión no tiene aviso. No hizo falta ninguna pieza vacía.

## 2. Resultado

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 8 |
| Pasaron | 4 |
| Fallaron | 4 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-467 | `test_la_sesion_dura_dos_horas_sin_actividad` | FALLÓ | `KeyError: 'sessionid'` |
| CP-468 | `test_un_pedido_de_htmx_lleva_la_pagina_al_inicio_de_sesion[descuentos:agregar_expiracion-get]` | FALLÓ | `assert None == '/login/?sesion_vencida=1'` |
| CP-468 | `test_un_pedido_de_htmx_lleva_la_pagina_al_inicio_de_sesion[descuentos:aplicar_expiracion-post]` | FALLÓ | `assert None == '/login/?sesion_vencida=1'` |
| CP-469 | `test_con_sesion_los_pedidos_de_htmx_no_cambian` | PASÓ | — |
| CP-469 | `test_un_pedido_normal_sigue_redirigiendo` | PASÓ | — |
| CP-470 | `test_el_inicio_de_sesion_avisa_que_la_sesion_vencio` | FALLÓ | `assert 'su sesión venció. inicie sesión nuevamente.' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n >\n…` |
| CP-470 | `test_sin_la_marca_no_hay_aviso` | PASÓ | — |
| CP-471 | `test_despues_de_iniciar_sesion_va_al_inventario` | PASÓ | — |

Fallan por su regla: la cookie de la sesión no se renueva en cada pedido (CP-467), un pedido de HTMX sin sesión no recibe `HX-Redirect` (CP-468) y la pantalla de inicio de sesión no tiene el aviso (CP-470).

Los que pasan verifican lo que no debe cambiar: el pedido normal sin sesión sigue redirigiendo y un pedido de HTMX con sesión se responde normalmente (CP-469), sin la marca no hay aviso (CP-470) y después de iniciar sesión se va al inventario (CP-471). Sus reglas se verifican además con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_General_1.md`).
