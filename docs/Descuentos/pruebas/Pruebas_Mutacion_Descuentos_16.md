# Pruebas: verificación por mutación, Descuentos, ejecución 16

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11c-2, la propuesta de lotes al fraccionar |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_16.md](Pruebas_FVerde_Descuentos_16.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_15.md](Pruebas_Mutacion_Descuentos_15.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en las vistas, el servicio o la plantilla) y se corrieron las pruebas del paso. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | DEP-07b ignora la propuesta | CP-483 | `test_aceptar_una_propuesta_que_carga_todo`, `test_aceptar_una_propuesta_que_no_carga_todo`, `test_con_una_propuesta_lleva_a_la_ventana_de_la_propuesta`, `test_falla_inesperada_al_aceptar`, `test_la_propuesta_de_lotes_abre_la_carga_de_lotes`, `test_la_ventana_de_la_propuesta` | Detectada |
| M02 | DEP-07b no guarda la propuesta | CP-484 | `test_aceptar_una_propuesta_que_carga_todo`, `test_aceptar_una_propuesta_que_no_carga_todo`, `test_falla_inesperada_al_aceptar`, `test_la_propuesta_de_lotes_abre_la_carga_de_lotes`, `test_la_ventana_de_la_propuesta` | Detectada |
| M03 | la ventana informa mal las unidades por cargar | CP-484 | `test_la_ventana_de_la_propuesta` | Detectada |
| M04 | "Cargar a mano" abre la ventana manual | CP-484 | `test_la_ventana_de_la_propuesta` | Detectada |
| M05 | la propuesta no pide la sesión | CP-488 | `test_acceso_a_la_propuesta` | Detectada |
| M06 | "Aceptar" pide otro permiso | CP-488 | `test_acceso_a_la_propuesta` | Detectada |
| M07 | "Aceptar" no suma los lotes de la misma fecha | CP-485 | `test_aceptar_una_propuesta_que_carga_todo` | Detectada |
| M08 | lo que falta completar se abre en la ventana manual | CP-486 | `test_aceptar_una_propuesta_que_no_carga_todo` | Detectada |
| M09 | "Cargar a mano" no descarta la propuesta | CP-487 | `test_cargar_a_mano` | Detectada |
| M10 | fraccionar no pide la carga de lotes | CP-490, CP-268 | `test_cuando_no_se_abre_la_carga_de_lotes`, `test_falla_de_descuentos_al_pedir_la_carga`, `test_la_propuesta_de_lotes_abre_la_carga_de_lotes`, `test_si_el_fraccionado_tiene_descuento_se_pide_la_carga_de_lotes` | Detectada |
| M11 | fraccionar pide la carga aunque el fraccionado no tenga descuento | CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes` | Detectada |
| M12 | fraccionar pide la carga del paquete | CP-490 | `test_la_propuesta_de_lotes_abre_la_carga_de_lotes`, `test_si_el_fraccionado_tiene_descuento_se_pide_la_carga_de_lotes` | Detectada |
| M13 | fraccionar no lleva a la ventana de los lotes | CP-490 | `test_la_propuesta_de_lotes_abre_la_carga_de_lotes`, `test_si_el_fraccionado_tiene_descuento_se_pide_la_carga_de_lotes` | Detectada |
| M14 | la falla al pedir la carga no se avisa | CP-492 | `test_falla_de_descuentos_al_pedir_la_carga` | Detectada |

**14 de 14 detectadas.**

## 3. Conclusión

Las 14 reglas del paso quedan detectadas por un caso de su propia regla. En la primera corrida M06 ("Aceptar" controla otro permiso) no se detectó: en CP-488 la propuesta cargaba todas las unidades, así que "Aceptar" seguía por "Confirmar", que vuelve a controlar el permiso de cargar lotes, y el usuario recibía igual que no tiene acceso. Con la aprobación del autor, CP-488 pasó a usar una propuesta que no carga todo (30 kg), con la que "Aceptar" no llega a guardar y tiene que controlar el acceso por sí mismo; repetida la mutación, CP-488 la detecta.
