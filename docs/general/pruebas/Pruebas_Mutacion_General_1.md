# Pruebas: verificación por mutación, General, ejecución 1

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Sesión del usuario (D-245 a D-247) |
| **Pruebas** | `apps/comun/tests/test_sesion.py` |
| **Fase verde** | [Pruebas_FVerde_General_1.md](Pruebas_FVerde_General_1.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la configuración, el middleware, la vista o la plantilla del inicio de sesión) y se corrieron las pruebas de la sesión. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la sesión dura otro tiempo | CP-467 | `test_la_sesion_dura_dos_horas_sin_actividad` | Detectada |
| M02 | un pedido no renueva el plazo | CP-467 | `test_la_sesion_dura_dos_horas_sin_actividad` | Detectada |
| M03 | cerrar el navegador cierra la sesión | CP-467 | `test_la_sesion_dura_dos_horas_sin_actividad` | Detectada |
| M04 | un pedido de HTMX sin sesión recibe la redirección normal | CP-468 | `test_un_pedido_de_htmx_lleva_la_pagina_al_inicio_de_sesion` | Detectada |
| M05 | un pedido normal sin sesión también recibe HX-Redirect | CP-469 | `test_un_pedido_normal_sigue_redirigiendo` | Detectada |
| M06 | la redirección no lleva la marca del aviso | CP-468 | `test_un_pedido_de_htmx_lleva_la_pagina_al_inicio_de_sesion` | Detectada |
| M07 | el aviso dice otra cosa | CP-470 | `test_el_inicio_de_sesion_avisa_que_la_sesion_vencio` | Detectada |
| M08 | el aviso aparece siempre | CP-470 | `test_sin_la_marca_no_hay_aviso` | Detectada |

**8 de 8 detectadas.**

## 3. Conclusión

Todas las reglas quedan detectadas por un caso de su propia regla.
