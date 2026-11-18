# Pruebas: verificación por mutación, Inventario, ejecución 17

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 8, baja de productos (CU-03 y CU-06) |
| **Pruebas** | `apps/inventario/tests/test_vistas_baja_producto.py` (CP-269, CP-271 a CP-280; CP-281 omitido) y `apps/usuarios/tests/test_servicios.py` (CP-270) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 18 y 19) |
| **Fase verde** | [Pruebas_FVerde_Inventario_35.md](Pruebas_FVerde_Inventario_35.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_16.md](Pruebas_Mutacion_Inventario_16.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto con la implementación del paso 8 (base de prueba `test_gamagestion_mutacion17`), se aplicó cada mutación por separado: cada una rompe **una** regla de la implementación (vistas, permiso, plantillas y el modal de aviso). Una mutación se detecta si hace fallar al menos un caso que pasaba en la línea base.

## 2. Resultado por mutación

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan (CP) | Resultado |
|---|---|---|---|---|
| M01 | pedir la baja no exige sesión | CP-269 | 1 (CP-269) | Detectada |
| M02 | "Confirmar" no exige sesión | CP-269 | 1 (CP-269) | Detectada |
| M03 | el empleado no tiene el permiso de dar de baja | CP-270, CP-271, CP-275, CP-278 | 18 (CP-270, CP-271, CP-273, CP-274, CP-275, CP-276, CP-277, CP-278, CP-279, CP-280) | Detectada |
| M04 | un rol sin el permiso (cajero) puede dar de baja | CP-270 | 1 (CP-270) | Detectada |
| M05 | el gerente no tiene el permiso de dar de baja | CP-270 | 1 (CP-270) | Detectada |
| M06 | el botón de baja se muestra sin el permiso | CP-271 | 1 (CP-271) | Detectada |
| M07 | el botón de baja no se muestra con el permiso | CP-271 | 1 (CP-271) | Detectada |
| M08 | los pedidos no controlan el permiso | CP-272 | 1 (CP-272) | Detectada |
| M09 | sin el permiso no se informa la falta de acceso | CP-272 | 1 (CP-272) | Detectada |
| M10 | un producto ya dado de baja se puede volver a dar de baja | CP-273 | 2 (CP-273) | Detectada |
| M11 | no se informa que el producto no existe | CP-273 | 4 (CP-273) | Detectada |
| M12 | se puede pedir la baja de un fraccionado | CP-274 | 2 (CP-274) | Detectada |
| M13 | no se informa que un fraccionado no se da de baja sin su paquete | CP-274 | 2 (CP-274) | Detectada |
| M14 | al pedir la baja no se consultan los pedidos pendientes | CP-277 | 1 (CP-277) | Detectada |
| M15 | al pedir la baja no se consultan las consultas pendientes | CP-277 | 1 (CP-277) | Detectada |
| M16 | al pedir la baja no se consultan las reservas del paquete | CP-277 | 1 (CP-277) | Detectada |
| M17 | al pedir la baja no se consultan las reservas del fraccionado | CP-277 | 1 (CP-277) | Detectada |
| M18 | lo que impide la baja no reemplaza a la confirmación | CP-277 | 4 (CP-277) | Detectada |
| M19 | la confirmación no nombra el producto | CP-275 | 1 (CP-275) | Detectada |
| M20 | la confirmación no informa el stock restante | CP-275, CP-276 | 2 (CP-275, CP-276) | Detectada |
| M21 | la confirmación no informa los descuentos | CP-275 | 1 (CP-275) | Detectada |
| M22 | la confirmación menciona descuentos aunque no haya | CP-276 | 1 (CP-276) | Detectada |
| M23 | la confirmación no informa el fraccionado | CP-275 | 1 (CP-275) | Detectada |
| M24 | la confirmación dice "1 paquetes" con un paquete |  | 0 () | **No detectada** |
| M25 | "Confirmar" no da de baja | CP-278 | 4 (CP-278, CP-279, CP-280) | Detectada |
| M26 | la operación se anuncia con otro nombre | CP-278, CP-280 | 3 (CP-278, CP-280) | Detectada |
| M27 | el detalle no nombra el fraccionado | CP-278, CP-280 | 2 (CP-278, CP-280) | Detectada |
| M28 | lo que impide la baja al confirmar se trata como falla inesperada | CP-279 | 1 (CP-279) | Detectada |
| M29 | lo que impide la baja al confirmar no se informa | CP-279 | 1 (CP-279) | Detectada |
| M30 | "Confirmar" no recarga la pantalla | CP-278, CP-280 | 3 (CP-278, CP-280) | Detectada |
| M31 | el mensaje de éxito (con fraccionado) no se informa | CP-278 | 1 (CP-278) | Detectada |
| M32 | el mensaje de éxito (sin fraccionado) no se informa | CP-278 | 1 (CP-278) | Detectada |
| M33 | la falla inesperada no se informa | CP-280 | 1 (CP-280) | Detectada |
| M34 | el modal de aviso no muestra el aviso | CP-272, CP-273, CP-274, CP-277, CP-279 | 12 (CP-272, CP-273, CP-274, CP-277, CP-279) | Detectada |

## 3. Cada caso nuevo falla con una mutación de su propia regla

| CP | Caso | Mutaciones de su regla que lo hacen fallar |
|---|---|---|
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_eliminar-post]` | M02 |
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:eliminar_producto-get]` | M01 |
| CP-270 | `test_permiso_de_baja_de_producto[cajero-False]` | M04 |
| CP-270 | `test_permiso_de_baja_de_producto[empleado-True]` | M03 |
| CP-270 | `test_permiso_de_baja_de_producto[gerente-True]` | M05 |
| CP-271 | `test_boton_de_baja_segun_el_permiso[False]` | M06 |
| CP-271 | `test_boton_de_baja_segun_el_permiso[True]` | M03, M07 |
| CP-272 | `test_sin_el_permiso_de_baja` | M08, M09, M34 |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-dado_de_baja]` | M10, M11, M34 |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-inexistente]` | M11, M34 |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-dado_de_baja]` | M10, M11, M34 |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-inexistente]` | M11, M34 |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:aplicar_eliminar-post]` | M12, M13, M34 |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:eliminar_producto-get]` | M12, M13, M34 |
| CP-275 | `test_pedir_la_baja_muestra_la_confirmacion` | M03, M19, M20, M21, M23 |
| CP-276 | `test_confirmacion_sin_fraccionado_ni_descuentos` | M20, M22 |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[consulta-paquete-consulta de disponibilidad pendiente]` | M15, M18, M34 |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[pedido-paquete-pedido pendiente]` | M14, M18, M34 |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-fraccionado-reserva pendiente]` | M17, M18, M34 |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-paquete-reserva pendiente]` | M16, M18, M34 |
| CP-278 | `test_confirmar_da_de_baja[False-Caja de tornillos 6x40-producto &quot;caja de tornillos 6x40&quot; dado de baja con \xe9xito]` | M03, M25, M26, M30, M32 |
| CP-278 | `test_confirmar_da_de_baja[True-Caja de clavos 2 pulgadas y Caja de clavos 2 pulgadas - a granel-productos &quot;caja de clavos 2 pulgadas&quot; y &quot;caja de clavos 2 pulgadas - a granel&quot; dados de baja con \xe9xito]` | M03, M25, M26, M27, M30, M31 |
| CP-279 | `test_lo_que_impide_la_baja_se_informa_al_confirmarla` | M28, M29, M34 |
| CP-280 | `test_falla_inesperada_al_dar_de_baja` | M26, M27, M30, M33 |

## 4. Mutación no detectada (decisión del autor)

| Mutación | Decisión |
|---|---|
| M24 ("1 paquetes" en el stock de la confirmación) | El autor decidió no agregar un caso para el singular del stock restante: queda sin prueba a propósito. |

## 5. Conclusión

- **33 de 34 mutaciones detectadas**; la que no, M24, queda sin prueba por decisión del autor.
- **24 de 24 casos nuevos fallan con una mutación de su propia regla**, incluidos los dos que pasaban en la fase roja 34 porque verifican que algo no ocurra (M04 y M06).

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion17/catalogo.py`, `mutacion17/ejecutar.py`, `mutacion17/base.xml`, `mutacion17/res_M*.xml`, `mutacion17/resultados.json` y `mutacion17/generar_reporte.py`.
