# Pruebas: verificación por mutación, Descuentos, ejecución 19

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 14, baja de descuento por expiración |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_19.md](Pruebas_FVerde_Descuentos_19.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_18.md](Pruebas_Mutacion_Descuentos_18.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en las vistas, el servicio o la plantilla) y se corrieron las pruebas del paso. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | un lote vencido de un descuento dado de baja se elimina y descuenta stock | CP-507 | `test_un_lote_vencido_no_se_elimina_ni_descuenta_stock` | Detectada |
| M02 | los lotes de un descuento dado de baja se descuentan | CP-508 | `test_sus_lotes_no_se_descuentan` | Detectada |
| M03 | pedir la baja no pide la sesión | CP-511 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M04 | confirmar la baja no pide la sesión | CP-511 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M05 | la baja no controla el permiso | CP-513 | `test_sin_el_permiso_de_baja` | Detectada |
| M06 | el botón de baja aparece sin el permiso | CP-512 | `test_boton_de_baja_segun_el_permiso` | Detectada |
| M07 | el empleado no tiene el permiso de baja | CP-512 | `test_boton_de_baja_segun_el_permiso`, `test_confirmar_da_de_baja_el_descuento`, `test_descuento_que_no_se_puede_dar_de_baja`, `test_despues_de_la_baja_sus_lotes_no_cuentan`, `test_falla_inesperada_al_dar_de_baja`, `test_pedir_la_baja_muestra_la_confirmacion`, `test_un_descuento_inactivo_tambien_se_da_de_baja` | Detectada |
| M08 | se admite dar de baja un descuento ya dado de baja | CP-517 | `test_descuento_que_no_se_puede_dar_de_baja` | Detectada |
| M09 | la confirmación no nombra el descuento | CP-514 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |
| M10 | la confirmación no dice a qué producto deja de aplicarse | CP-514 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |
| M11 | "Confirmar" no da de baja | CP-515, CP-516 | `test_confirmar_da_de_baja_el_descuento`, `test_despues_de_la_baja_sus_lotes_no_cuentan`, `test_falla_inesperada_al_dar_de_baja`, `test_un_descuento_inactivo_tambien_se_da_de_baja` | Detectada |
| M12 | el anuncio lleva otro nombre de operación | CP-515, CP-518 | `test_confirmar_da_de_baja_el_descuento`, `test_falla_inesperada_al_dar_de_baja` | Detectada |
| M13 | la falla inesperada no se informa | CP-518 | `test_falla_inesperada_al_dar_de_baja` | Detectada |

**13 de 13 detectadas.**

## 3. Conclusión

Todas las reglas del paso 14 quedan detectadas por un caso de su propia regla: los lotes de un descuento dado de baja no se eliminan al vencer ni se descuentan (CP-507 y CP-508), la sesión y el permiso (CP-511 a CP-513), el descuento que no se puede dar de baja (CP-517), la confirmación (CP-514) y la baja, con su anuncio y la falla inesperada (CP-515, CP-516 y CP-518). CP-509, CP-510 y CP-519 prueban que el resto del sistema ignora esos lotes.
