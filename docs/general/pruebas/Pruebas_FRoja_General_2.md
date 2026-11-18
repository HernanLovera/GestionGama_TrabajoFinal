# Pruebas — Fase roja 2 (TDD) — General

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Token CSRF de los pedidos de HTMX, declarado una sola vez en la página (D-249) |
| **Pruebas** | `apps/comun/tests/test_csrf.py` (CP-473 a CP-475) |
| **Documento de pruebas** | [PRUEBAS_general.md](PRUEBAS_general.md) (sección 2) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

El código queda como estaba: `base.html` no declara el token en `<body>`. Solo lo declaran los botones Activar y Desactivar de la pestaña por plazo y la raíz de la ventana para modificar los lotes, y la cruz del alta automática del descuento por expiración no lo envía. Las pruebas usan un cliente que controla el token CSRF. No hizo falta ninguna pieza vacía.

## 2. Resultado

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 3 |
| Pasaron | 1 |
| Fallaron | 2 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-473 | `test_la_pagina_declara_el_token_una_sola_vez` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'group'` |
| CP-474 | `test_un_boton_fuera_de_un_formulario_se_acepta_con_el_token` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'group'` |
| CP-475 | `test_sin_el_token_el_pedido_se_rechaza` | PASÓ | — |

Fallan por su regla: la página no declara el token en `<body>` (CP-473), así que un botón fuera de un formulario no tiene un token para enviar (CP-474). Por eso la cruz del alta automática recibe 403 en el navegador.

El que pasa verifica lo que no debe cambiar: sin el token, el pedido se sigue rechazando (CP-475). La parte de CP-473 que controla que el token no se repita se verifica con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_General_2.md`).
