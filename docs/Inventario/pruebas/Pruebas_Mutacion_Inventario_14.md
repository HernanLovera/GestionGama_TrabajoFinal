# Pruebas: verificación por mutación, Inventario, ejecución 14

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento de productos (CU-25) |
| **Pruebas** | `apps/inventario/tests/test_vistas_fraccionar.py` (CP-248, CP-250 a CP-267; CP-268 omitido) y `apps/usuarios/tests/test_servicios.py` (CP-249) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 16 y 17) |
| **Fase verde** | [Pruebas_FVerde_Inventario_32.md](Pruebas_FVerde_Inventario_32.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_13.md](Pruebas_Mutacion_Inventario_13.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto con la implementación del paso 7 (base de prueba `test_gamagestion_mutacion14`; línea base: 81 casos pasan y 1 se omite), se aplicó cada mutación por separado: cada una rompe **una** regla de la implementación (vistas, formulario, permiso, plantillas y `formatear_decimal`). Una mutación se detecta si hace fallar al menos un caso que pasaba en la línea base. M50 se agregó después de la primera corrida, para el caso del gerente de CP-249, que no tenía una mutación propia.

## 2. Resultado por mutación

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan (CP) | Resultado |
|---|---|---|---|---|
| M01 | el formulario no exige sesión | CP-248 | 1 (CP-248) | Detectada |
| M02 | "Guardar" no exige sesión | CP-248 | 1 (CP-248) | Detectada |
| M03 | "Cancelar" no exige sesión | CP-248 | 1 (CP-248) | Detectada |
| M04 | "Confirmar" no exige sesión | CP-248 | 1 (CP-248) | Detectada |
| M05 | el empleado no tiene el permiso de fraccionar | CP-249, CP-250, CP-251, CP-253, CP-260 | 42 (CP-249, CP-250, CP-251, CP-253, CP-254, CP-255, CP-256, CP-257, CP-258, CP-259, CP-260, CP-261, CP-262, CP-263, CP-264, CP-265, CP-266, CP-267) | Detectada |
| M06 | un rol sin el permiso (cajero) puede fraccionar | CP-249 | 1 (CP-249) | Detectada |
| M07 | el botón se muestra sin el permiso | CP-250 | 1 (CP-250) | Detectada |
| M08 | el botón se muestra en los empaquetados no fraccionables | CP-251 | 1 (CP-251) | Detectada |
| M09 | el botón no nombra el paquete | CP-251 | 1 (CP-251) | Detectada |
| M10 | los pedidos no controlan el permiso | CP-252 | 1 (CP-252) | Detectada |
| M11 | sin el permiso no se informa la falta de acceso | CP-252 | 1 (CP-252) | Detectada |
| M12 | un producto dado de baja se puede fraccionar | CP-254 | 4 (CP-254) | Detectada |
| M13 | no se informa que el producto no existe | CP-254 | 8 (CP-254) | Detectada |
| M14 | un fraccionado se puede fraccionar | CP-255 | 4 (CP-255) | Detectada |
| M15 | un empaquetado no fraccionable se puede fraccionar | CP-255 | 4 (CP-255) | Detectada |
| M16 | no se informa que el producto es no fraccionable | CP-255 | 8 (CP-255) | Detectada |
| M17 | sin stock se puede pedir el fraccionamiento | CP-256 | 3 (CP-256) | Detectada |
| M18 | sin stock no se informa que no hay paquetes | CP-256 | 3 (CP-256) | Detectada |
| M19 | el formulario no muestra los paquetes disponibles | CP-253 | 2 (CP-253) | Detectada |
| M20 | el formulario no muestra el contenido de cada paquete | CP-253 | 2 (CP-253) | Detectada |
| M21 | el formulario no muestra lo que se obtiene por paquete | CP-253 | 2 (CP-253) | Detectada |
| M22 | las cantidades con decimales se muestran con punto |  | 0 () | **No detectada** |
| M23 | la confirmación no nombra el producto | CP-257 | 1 (CP-257) | Detectada |
| M24 | la confirmación no dice cuántos paquetes | CP-257 | 1 (CP-257) | Detectada |
| M25 | "Guardar" pide la confirmación aunque la cantidad sea inválida | CP-263 | 6 (CP-263, CP-264) | Detectada |
| M26 | no se advierte aunque el paquete quede por debajo del umbral | CP-258 | 1 (CP-258) | Detectada |
| M27 | se advierte aunque el paquete no quede por debajo del umbral | CP-258 | 1 (CP-258) | Detectada |
| M28 | se advierte también cuando el stock queda igual al umbral | CP-258 | 1 (CP-258) | Detectada |
| M29 | la advertencia no dice que se inicia la reposición automática | CP-258 | 1 (CP-258) | Detectada |
| M30 | "Cancelar" no conserva la cantidad | CP-259 | 1 (CP-259) | Detectada |
| M31 | la confirmación dice "1 paquetes" con un paquete |  | 0 () | **No detectada** |
| M32 | la cantidad no es obligatoria | CP-263 | 1 (CP-263) | Detectada |
| M33 | la cantidad acepta 0 | CP-263 | 1 (CP-263) | Detectada |
| M34 | la cantidad acepta decimales | CP-263 | 1 (CP-263) | Detectada |
| M35 | la cantidad puede superar el stock | CP-264 | 1 (CP-264) | Detectada |
| M36 | el error de stock no informa los paquetes disponibles | CP-264 | 1 (CP-264) | Detectada |
| M37 | no se puede fraccionar todo el stock | CP-265 | 1 (CP-265) | Detectada |
| M38 | "Confirmar" fracciona aunque la cantidad sea inválida | CP-266 | 0 () | **No detectada** |
| M39 | la operación se anuncia con otro nombre | CP-260, CP-267 | 3 (CP-260, CP-267) | Detectada |
| M40 | el detalle del éxito no dice lo obtenido | CP-260, CP-261 | 3 (CP-260, CP-261) | Detectada |
| M41 | en un producto por peso, el detalle dice unidades | CP-261 | 1 (CP-261) | Detectada |
| M42 | el detalle dice "1 unidades" con una unidad |  | 0 () | **No detectada** |
| M43 | el detalle dice "1 paquetes" con un paquete | CP-260 | 1 (CP-260) | Detectada |
| M44 | la vista no indica el detalle de la falla | CP-267 | 1 (CP-267) | Detectada |
| M45 | "Confirmar" no recarga la pantalla | CP-260, CP-262, CP-267 | 4 (CP-260, CP-262, CP-267) | Detectada |
| M46 | el mensaje de éxito (varios paquetes) no se informa | CP-260 | 1 (CP-260) | Detectada |
| M47 | el mensaje de éxito (un paquete) no se informa | CP-260 | 1 (CP-260) | Detectada |
| M48 | la falla inesperada no se informa | CP-267 | 1 (CP-267) | Detectada |
| M49 | un error del modelo al fraccionar no se muestra |  | 0 () | **No detectada** |
| M50 | el gerente no tiene el permiso de fraccionar | CP-249 | 1 (CP-249) | Detectada |

## 3. Cada caso nuevo falla con una mutación de su propia regla

| CP | Caso | Mutaciones de su regla que lo hacen fallar |
|---|---|---|
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_fraccionar-post]` | M04 |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_fraccionar-post]` | M02 |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:fraccionar_producto-get]` | M01 |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_fraccionar-post]` | M03 |
| CP-249 | `test_permiso_de_fraccionar_producto[cajero-False]` | M06 |
| CP-249 | `test_permiso_de_fraccionar_producto[empleado-True]` | M05 |
| CP-249 | `test_permiso_de_fraccionar_producto[gerente-True]` | M50 |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[False]` | M07 |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[True]` | M05 |
| CP-251 | `test_boton_de_fraccionar_solo_en_los_empaquetados_fraccionables` | M05, M08, M09 |
| CP-252 | `test_sin_el_permiso_de_fraccionar` | M10, M11 |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | M05, M19, M20, M21 |
| CP-253 | `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | M05, M19, M20, M21 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-dado_de_baja]` | M12, M13 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-inexistente]` | M13 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-dado_de_baja]` | M12, M13 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-inexistente]` | M13 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-dado_de_baja]` | M12, M13 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-inexistente]` | M13 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-dado_de_baja]` | M12, M13 |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-inexistente]` | M13 |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-fraccionado]` | M14, M16 |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-no_fraccionable]` | M15, M16 |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-fraccionado]` | M14, M16 |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-no_fraccionable]` | M15, M16 |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-fraccionado]` | M14, M16 |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-no_fraccionable]` | M15, M16 |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-fraccionado]` | M14, M16 |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-no_fraccionable]` | M15, M16 |
| CP-256 | `test_sin_paquetes_disponibles[inventario:aplicar_fraccionar]` | M17, M18 |
| CP-256 | `test_sin_paquetes_disponibles[inventario:confirmar_fraccionar]` | M17, M18 |
| CP-256 | `test_sin_paquetes_disponibles[inventario:fraccionar_producto]` | M17, M18 |
| CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar` | M23, M24 |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[30-False]` | M27, M28 |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[31-True]` | M26, M29 |
| CP-259 | `test_cancelar_vuelve_al_formulario_con_la_cantidad` | M30 |
| CP-260 | `test_confirmar_fracciona[1-39-100-1 paquete de "Caja de clavos 2 pulgadas" \u2192 100 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccion\xf3 1 paquete de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | M05, M39, M40, M43, M45, M47 |
| CP-260 | `test_confirmar_fracciona[2-38-200-2 paquetes de "Caja de clavos 2 pulgadas" \u2192 200 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccionaron 2 paquetes de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | M05, M39, M40, M45, M46 |
| CP-261 | `test_confirmar_un_producto_por_peso` | M40, M41 |
| CP-262 | `test_confirmar_por_debajo_del_umbral_inicia_la_reposicion` | M45 |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[-1]` | M25 |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[0]` | M25, M33 |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[1.5]` | M25, M34 |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[]` | M25, M32 |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[dos]` | M25 |
| CP-264 | `test_una_cantidad_mayor_al_stock_informa_los_paquetes_disponibles` | M35, M36 |
| CP-265 | `test_fraccionar_todo_el_stock` | M37 |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[0]` | — |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[41]` | — |
| CP-267 | `test_falla_inesperada_al_fraccionar` | M39, M44, M45, M48 |

## 4. Hallazgos (a decisión del autor)

| Mutación | Qué muestra |
|---|---|
| M22 | Ningún caso muestra una cantidad con decimales, así que no se verifica la coma decimal (D-138: "12,5 kg"). |
| M31 | Ningún caso pide la confirmación de **1** paquete, así que no se verifica el singular en "¿Está seguro de que quiere fraccionar 1 paquete…?" (sí se verifica en el detalle y en el mensaje de éxito, CP-260). |
| M42 | Ningún caso obtiene **1** unidad (un paquete con una sola unidad), así que no se verifica "1 unidad" en el detalle. Este singular no está en las decisiones: lo agregó la implementación. |
| M38 y M49 | Son equivalentes entre sí: "Confirmar" controla la cantidad dos veces, en el formulario y en el modelo (`fraccionar()`), y cualquiera de los dos muestra el error en el campo. Si se quita uno, el otro lo cubre y CP-266 sigue pasando; por eso los dos casos de CP-266 no tienen una mutación propia que los haga fallar. |

## 5. Conclusión

- **45 de 50 mutaciones detectadas.**
- **48 de 50 casos nuevos fallan con una mutación de su propia regla**; los dos que no son los de CP-266 (sección 4).

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion14/catalogo.py`, `mutacion14/ejecutar.py`, `mutacion14/base.xml`, `mutacion14/res_M*.xml`, `mutacion14/resultados.json` y `mutacion14/generar_reporte.py`.
