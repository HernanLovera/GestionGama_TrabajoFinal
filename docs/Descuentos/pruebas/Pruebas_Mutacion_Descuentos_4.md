# Pruebas: verificación por mutación, Descuentos, ejecución 4

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 3, pantalla de descuentos |
| **Pruebas** | `apps/descuentos/tests/test_vistas_descuentos.py` y `apps/descuentos/tests/test_models.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_4.md](Pruebas_FVerde_Descuentos_4.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_3.md](Pruebas_Mutacion_Descuentos_3.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista, las plantillas, el menú o el modelo) y se corrieron las pruebas indicadas. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | no se pide la sesión | CP-352 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | no se controla el permiso | CP-353 | `test_sin_el_permiso_de_ver_los_descuentos` | Detectada |
| M03 | el botón del menú aparece sin el permiso | CP-354 | `test_boton_del_menu_segun_el_permiso` | Detectada |
| M04 | una pestaña desconocida da error | CP-355 | `test_pestana_por_plazo` | Detectada |
| M05 | se listan los descuentos dados de baja | CP-355, CP-356 | `test_buscar_por_nombre`, `test_filtrar_por_estado`, `test_pestana_por_expiracion`, `test_pestana_por_plazo` | Detectada |
| M06 | la tabla de plazo muestra otra fecha de inicio | CP-357 | `test_datos_de_cada_descuento_por_plazo` | Detectada |
| M07 | no se cuentan los lotes | CP-358 | `test_datos_de_cada_descuento_por_expiracion` | Detectada |
| M08 | la columna de días muestra otro dato | CP-358 | `test_datos_de_cada_descuento_por_expiracion` | Detectada |
| M09 | el precio rebajado no aplica el porcentaje | CP-358 | `test_datos_de_cada_descuento_por_expiracion`, `test_precio_rebajado_con_el_porcentaje_del_descuento` | Detectada |
| M10 | el precio rebajado se redondea hacia abajo | CP-369 | `test_precio_rebajado_con_el_porcentaje_del_descuento` | Detectada |
| M11 | todos los productos se muestran como fraccionados | CP-358 | `test_datos_de_cada_descuento_por_expiracion` | Detectada |
| M12 | el indicador no distingue un plazo desactivado | CP-359 | `test_indicador_de_la_duracion` | Detectada |
| M13 | el indicador no tiene en cuenta la fecha del día | CP-359 | `test_indicador_de_la_duracion` | Detectada |
| M14 | otra cantidad de descuentos por página | CP-360 | `test_paginacion_y_total` | Detectada |
| M15 | el total no va en singular | CP-361 | `test_total_en_singular` | Detectada |
| M16 | sin resultados no se avisa | CP-362 | `test_sin_resultados` | Detectada |
| M17 | mostrar la lista quita los lotes vencidos | CP-363 | `test_la_lista_no_modifica_los_lotes` | Detectada |
| M18 | el filtro por estado no restringe | CP-364, CP-366 | `test_filtrar_por_estado`, `test_los_filtros_se_combinan` | Detectada |
| M19 | un estado desconocido restringe | CP-364 | `test_filtrar_por_estado` | Detectada |
| M20 | la búsqueda distingue mayúsculas | CP-365 | `test_buscar_por_nombre`, `test_los_filtros_se_combinan` | Detectada |
| M21 | la búsqueda solo encuentra el inicio del nombre | CP-365 | `test_buscar_por_nombre`, `test_datos_de_cada_descuento_por_expiracion`, `test_los_filtros_se_combinan` | Detectada |
| M22 | una búsqueda de solo espacios restringe | CP-365 | `test_buscar_por_nombre` | Detectada |
| M23 | vuelve el botón Buscar | CP-367 | `test_busqueda_sin_boton` | Detectada |

**23 de 23 detectadas.**

## 3. Hallazgo (decisión del autor)

En la primera corrida, M10 (el precio rebajado se redondea hacia abajo) no se detectaba: los precios de CP-358 daban exactos y el método no tenía una prueba propia en el modelo. El autor aprobó agregar CP-369 (con un precio que termina en medio centavo); se lo vio fallar con la mutación ([fase roja 5](Pruebas_FRoja_Descuentos_5.md), ejecución 2) y la tabla de arriba muestra M09 y M10 corridas de nuevo con el caso agregado.

## 4. Fuera de la verificación

CP-368 (las consultas no se anuncian) no tiene mutación propia: la vista no anuncia nada y no hay una línea que romper sin agregar código.
