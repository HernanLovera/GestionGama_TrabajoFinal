# Pruebas: verificación por mutación, General, ejecución 2

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Token CSRF de los pedidos de HTMX (D-249) |
| **Pruebas** | `apps/comun/tests/test_csrf.py` |
| **Fase verde** | [Pruebas_FVerde_General_2.md](Pruebas_FVerde_General_2.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en `base.html` o en las plantillas que lo declaraban) y se corrieron las pruebas del token CSRF. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la página no declara el token | CP-473, CP-474 | `test_la_pagina_declara_el_token_una_sola_vez`, `test_un_boton_fuera_de_un_formulario_se_acepta_con_el_token` | Detectada |
| M02 | la página declara el token con otro encabezado | CP-473, CP-474 | `test_la_pagina_declara_el_token_una_sola_vez`, `test_un_boton_fuera_de_un_formulario_se_acepta_con_el_token` | Detectada |
| M03 | los botones de la tabla repiten el token | CP-473 | `test_la_pagina_declara_el_token_una_sola_vez` | Detectada |
| M04 | la ventana de los lotes repite el token | CP-473 | `test_la_pagina_declara_el_token_una_sola_vez` | Detectada |
| M05 | la protección CSRF se desactiva | CP-475 | `test_sin_el_token_el_pedido_se_rechaza` | Detectada |

**5 de 5 detectadas.**

## 3. Conclusión

Todas las reglas quedan detectadas por un caso de su propia regla: la declaración del token en `<body>` (CP-473 y CP-474), que no se repita en los botones ni en las ventanas (CP-473) y que la protección siga activa (CP-475). El botón del tema usa JavaScript sin HTMX y no se puede ejercitar con estas pruebas: lo verifica el autor a mano.
