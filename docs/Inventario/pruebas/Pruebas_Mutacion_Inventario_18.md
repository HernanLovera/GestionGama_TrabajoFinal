# Pruebas: verificación por mutación, Inventario, ejecución 18

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de inventario: el stock no se modifica a mano (D-179 a D-181) |
| **Pruebas** | `apps/inventario/tests/test_models.py` y `apps/inventario/tests/test_vistas_modificar_producto.py` |
| **Fase verde** | [Pruebas_FVerde_Inventario_36.md](Pruebas_FVerde_Inventario_36.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_17.md](Pruebas_Mutacion_Inventario_17.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota) y se corrieron las pruebas indicadas. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el formulario del empaquetado vuelve a recibir el stock | CP-202, CP-207 | `test_confirmar_modifica_el_empaquetado`, `test_falla_inesperada_al_modificar`, `test_formulario_del_empaquetado_con_sus_datos_actuales`, `test_modificar_un_empaquetado_actualiza_su_fraccionado`, `test_precio_de_compra_cero_es_valido` | Detectada |
| M02 | el formulario del fraccionado vuelve a recibir el stock | CP-203, CP-209 | `test_confirmar_modifica_el_fraccionado`, `test_formulario_del_fraccionado_con_sus_datos_actuales` | Detectada |
| M03 | la pantalla del empaquetado vuelve a mostrar el campo de stock | CP-202 | `test_formulario_del_empaquetado_con_sus_datos_actuales` | Detectada |
| M04 | la pantalla del fraccionado vuelve a mostrar el campo de stock | CP-203 | `test_formulario_del_fraccionado_con_sus_datos_actuales` | Detectada |
| M05 | un proceso que baja el stock bajo el umbral no inicia la reposición | CP-96 | `test_falla_de_la_reposicion_no_deshace_el_fraccionamiento`, `test_fraccionar_bajo_el_umbral_inicia_la_reposicion` | Detectada |
| M06 | un cambio de stock del empaquetado no ajusta los lotes | CP-103, CP-104, CP-126, CP-127 | `test_aumento_de_stock_solicita_cargar_lotes`, `test_disminucion_de_stock_descuenta_de_los_lotes`, `test_falla_del_aviso_deshace_el_cambio_de_stock` | Detectada |
| M07 | un cambio de stock del fraccionado no ajusta los lotes | CP-103, CP-104, CP-126 | `test_disminucion_de_stock_descuenta_de_los_lotes`, `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado` | Detectada |
| M08 | la modificación del fraccionado no cambia el nombre | CP-76, CP-209 | `test_confirmar_modifica_el_fraccionado`, `test_datos_invalidos`, `test_modifica_el_nombre`, `test_no_altera_los_datos_propios_del_fraccionado` | Detectada |

**8 de 8 detectadas.**

## 3. Fuera de la verificación

El admin (solo lectura de los datos que la pantalla no permite modificar) no tiene pruebas: es una herramienta de desarrollo y, como en IMPL-048, se adapta sin pruebas por decisión del autor.
