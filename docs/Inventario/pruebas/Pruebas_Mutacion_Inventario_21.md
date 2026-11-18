# Pruebas: verificación por mutación, Inventario, ejecución 21

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: la ventana del historial de un producto |
| **Pruebas** | `apps/inventario/tests/test_vistas_historial.py` (CP-551 a CP-557) |
| **Fase verde** | [Pruebas_FVerde_Inventario_39.md](Pruebas_FVerde_Inventario_39.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_20.md](Pruebas_Mutacion_Inventario_20.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista o en las plantillas) y se corrieron las pruebas de la ventana del historial. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | no se pide la sesión | CP-551 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | la fila no tiene el botón del historial | CP-552 | `test_boton_a_la_derecha_del_nombre_en_cada_fila` | Detectada |
| M03 | las entradas van de la más vieja a la más reciente | CP-553, CP-557 | `test_las_entradas_se_muestran_de_a_diez`, `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |
| M04 | el título no dice de qué producto es el historial | CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |
| M05 | la fecha se muestra sin la hora | CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |
| M06 | el precio de venta no usa el formato del inventario | CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |
| M07 | el precio de compra no usa el formato del inventario | CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |
| M08 | el precio de compra vacío no muestra la raya | CP-554 | `test_un_fraccionado_no_tiene_compra_umbral_ni_reposicion` | Detectada |
| M09 | el umbral vacío se muestra como None | CP-554 | `test_un_fraccionado_no_tiene_compra_umbral_ni_reposicion` | Detectada |
| M10 | falta la columna de la reposición | CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |
| M11 | se pide el permiso de ver el inventario | CP-555 | `test_es_de_solo_lectura_y_no_controla_mas_que_la_sesion` | Detectada |
| M12 | se controla que el producto esté activo | CP-555 | `test_es_de_solo_lectura_y_no_controla_mas_que_la_sesion` | Detectada |
| M13 | el producto inexistente no se informa | CP-556 | `test_producto_inexistente` | Detectada |
| M14 | las entradas se muestran de a veinte | CP-557 | `test_las_entradas_se_muestran_de_a_diez` | Detectada |
| M15 | una página que no existe no muestra la más cercana | CP-557 | `test_las_entradas_se_muestran_de_a_diez` | Detectada |
| M16 | no se muestra la página actual ni el total | CP-557 | `test_las_entradas_se_muestran_de_a_diez` | Detectada |
| M17 | falta el botón de la página siguiente | CP-557 | `test_las_entradas_se_muestran_de_a_diez` | Detectada |
| M18 | la consulta se anuncia | CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |

**18 de 18 detectadas.**

## 3. Conclusión

Todas las reglas de la ventana del historial quedan detectadas por un caso de su propia regla: la sesión, el botón de cada fila, el orden de las entradas, el título, las columnas, el formato de las fechas y los precios, la raya de los datos que no tiene un fraccionado, que no se pida un permiso ni se controle la baja, el producto inexistente, la paginación de a diez y que la consulta no se anuncie.
