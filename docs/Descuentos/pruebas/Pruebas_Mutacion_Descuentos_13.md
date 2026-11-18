# Pruebas: verificación por mutación, Descuentos, ejecución 13

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11b, ver y modificar los lotes |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_13.md](Pruebas_FVerde_Descuentos_13.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_12.md](Pruebas_Mutacion_Descuentos_12.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en el formulario, las vistas o las plantillas) y se corrieron las pruebas de los lotes. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | ver los lotes no pide la sesión | CP-449 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | modificar no pide la sesión | CP-449 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M03 | "+" no pide la sesión | CP-449 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M04 | "-" no pide la sesión | CP-449 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M05 | "Confirmar" no pide la sesión | CP-449 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M06 | las ventanas no controlan el permiso | CP-450, CP-452 | `test_sin_el_permiso_de_cargar_lotes`, `test_sin_el_permiso_de_ver_los_descuentos` | Detectada |
| M07 | "Modificar lotes" aparece sin el permiso | CP-451 | `test_boton_modificar_lotes_segun_el_permiso` | Detectada |
| M08 | el empleado no tiene el permiso de cargar lotes | CP-451 | `test_agregar_con_una_fecha_que_ya_esta_suma_las_cantidades`, `test_agregar_suma_el_lote_a_la_lista`, `test_boton_modificar_lotes_segun_el_permiso`, `test_confirmar_guarda_los_lotes`, `test_confirmar_una_lista_que_no_se_puede_guardar`, `test_descuento_que_no_admite_los_lotes`, `test_falla_inesperada_al_guardar`, `test_la_ventana_empieza_con_los_lotes_guardados`, `test_quitar_saca_el_lote_de_la_lista`, `test_quitar_un_lote_que_no_esta_no_cambia_la_lista`, `test_sin_la_lista_de_la_ventana`, `test_sin_lotes_cargados`, `test_un_lote_invalido_se_informa_en_su_campo`, `test_valores_limite_validos` | Detectada |
| M09 | se admite un descuento dado de baja | CP-453 | `test_descuento_que_no_admite_los_lotes` | Detectada |
| M10 | un descuento que no admite los lotes avisa otra cosa | CP-453 | `test_descuento_que_no_admite_los_lotes` | Detectada |
| M11 | "Ver (N)" no abre la ventana de los lotes | CP-454 | `test_ver_cuenta_los_lotes_y_avisa_lo_que_falta_cargar` | Detectada |
| M12 | el aviso aparece aunque no falte nada | CP-454 | `test_sin_unidades_por_cargar_no_hay_aviso` | Detectada |
| M13 | el aviso no aparece cuando faltan unidades | CP-454 | `test_ver_cuenta_los_lotes_y_avisa_lo_que_falta_cargar` | Detectada |
| M14 | el precio con descuento no aplica el porcentaje | CP-455 | `test_muestra_el_producto_y_sus_lotes` | Detectada |
| M15 | los lotes no van desde el que vence primero | CP-455 | `test_muestra_el_producto_y_sus_lotes` | Detectada |
| M16 | sin lotes no se informa | CP-456 | `test_sin_lotes_cargados` | Detectada |
| M17 | volver a abrir no descarta lo que no se confirmó | CP-457 | `test_la_ventana_empieza_con_los_lotes_guardados` | Detectada |
| M18 | la lista no se ordena por vencimiento | CP-458 | `test_agregar_suma_el_lote_a_la_lista`, `test_valores_limite_validos` | Detectada |
| M19 | un lote con la misma fecha no se suma | CP-459 | `test_agregar_con_una_fecha_que_ya_esta_suma_las_cantidades` | Detectada |
| M20 | los identificadores provisorios no empiezan en nuevo-1 | CP-458 | `test_agregar_suma_el_lote_a_la_lista`, `test_quitar_saca_el_lote_de_la_lista` | Detectada |
| M21 | "-" no saca el lote | CP-460 | `test_quitar_saca_el_lote_de_la_lista` | Detectada |
| M22 | se admite una cantidad con decimales en un producto por unidades | CP-461 | `test_un_lote_invalido_se_informa_en_su_campo` | Detectada |
| M23 | se admite más de lo que falta cargar | CP-461 | `test_un_lote_invalido_se_informa_en_su_campo` | Detectada |
| M24 | se admite una cantidad de 0 o negativa | CP-461 | `test_un_lote_invalido_se_informa_en_su_campo` | Detectada |
| M25 | se admite una fecha pasada | CP-461 | `test_un_lote_invalido_se_informa_en_su_campo` | Detectada |
| M26 | un lote que vence hoy se rechaza | CP-462 | `test_valores_limite_validos` | Detectada |
| M27 | un fraccionado por peso no admite dos decimales | CP-462 | `test_valores_limite_validos` | Detectada |
| M28 | se puede confirmar con unidades por cargar | CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar` | Detectada |
| M29 | el anuncio lleva otro nombre de operación | CP-463, CP-465 | `test_confirmar_guarda_los_lotes`, `test_falla_inesperada_al_guardar` | Detectada |
| M30 | el mensaje de éxito no nombra al descuento | CP-463 | `test_confirmar_guarda_los_lotes` | Detectada |
| M31 | la falla inesperada no se informa | CP-465 | `test_falla_inesperada_al_guardar` | Detectada |
| M32 | sin la lista no se pide volver a abrir la ventana | CP-466 | `test_sin_la_lista_de_la_ventana` | Detectada |

**32 de 32 detectadas.**

## 3. Conclusión

Todas las reglas del paso 11b quedan detectadas por un caso de su propia regla. En la primera corrida M11 (el botón "Ver (N)" abre otra ventana) no se detectó: CP-454 buscaba la dirección de la ventana de los lotes en la página, y la de modificarlos la contiene como prefijo. Con la aprobación del autor, CP-454 pasó a comprobar el atributo completo del botón (`hx-get="…"`); repetida la mutación, CP-454 la detecta.
