# Pruebas: verificación por mutación, Descuentos, ejecución 9

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 8, consulta de descuento por plazo |
| **Pruebas** | `apps/descuentos/tests/test_vistas_consulta_plazo.py` y `apps/descuentos/tests/test_vistas_baja_plazo.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_9.md](Pruebas_FVerde_Descuentos_9.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_8.md](Pruebas_Mutacion_Descuentos_8.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista, la ventana de la consulta o la tabla de plazos) y se corrieron las pruebas de la consulta y de la baja. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la consulta no pide la sesión | CP-416 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | la consulta no controla el permiso de ver los descuentos | CP-417 | `test_sin_el_permiso_de_ver_los_descuentos` | Detectada |
| M03 | sin el permiso se avisa otra cosa | CP-417 | `test_sin_el_permiso_de_ver_los_descuentos` | Detectada |
| M04 | se puede consultar un descuento dado de baja | CP-421 | `test_descuento_que_no_se_puede_consultar` | Detectada |
| M05 | si el descuento no existe se avisa otra cosa | CP-421 | `test_descuento_que_no_se_puede_consultar` | Detectada |
| M06 | la consulta no muestra el nombre del descuento | CP-419 | `test_muestra_el_descuento_y_sus_productos` | Detectada |
| M07 | la consulta muestra otra fecha de inicio | CP-419 | `test_muestra_el_descuento_y_sus_productos` | Detectada |
| M08 | los productos no se ordenan por nombre | CP-419 | `test_muestra_el_descuento_y_sus_productos` | Detectada |
| M09 | el precio con descuento no aplica el porcentaje | CP-419 | `test_muestra_el_descuento_y_sus_productos` | Detectada |
| M10 | los productos dados de baja no se muestran | CP-420 | `test_un_producto_dado_de_baja_aparece_tachado` | Detectada |
| M11 | un producto dado de baja no aparece tachado | CP-420 | `test_un_producto_dado_de_baja_aparece_tachado` | Detectada |
| M12 | todos los productos aparecen tachados | CP-420 | `test_un_producto_dado_de_baja_aparece_tachado` | Detectada |
| M13 | un producto dado de baja no lleva la aclaración | CP-420 | `test_un_producto_dado_de_baja_aparece_tachado` | Detectada |
| M14 | "Ver (N)" no cuenta los productos dados de baja | CP-418 | `test_ver_cuenta_todos_los_productos` | Detectada |
| M15 | la confirmación de la baja cuenta los productos dados de baja | CP-411 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |

**15 de 15 detectadas.**

## 3. Conclusión

Todas las reglas del paso 8 quedan detectadas por un caso de su propia regla, incluidas las dos formas de contar los productos (D-213).
