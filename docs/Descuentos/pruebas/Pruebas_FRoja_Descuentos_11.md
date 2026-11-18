# Pruebas — Fase roja 11 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 9, alta automática del descuento por expiración (CU-90) y DEP-07a |
| **Pruebas** | `apps/descuentos/tests/test_vistas_alta_expiracion.py` (CP-423 y CP-425 a CP-435), CP-424 en `apps/descuentos/tests/test_servicios.py` y CP-111 en `apps/inventario/tests/test_vistas_alta_producto.py` |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 14) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_9.md](Pruebas_FVerde_Descuentos_9.md); antes, en inventario, [Pruebas_FVerde_Inventario_37.md](../../Inventario/pruebas/Pruebas_FVerde_Inventario_37.md) (corrección de DEP-07a) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La ventana del alta automática no existía: sus tres URL (`alta_automatica_expiracion`, `aplicar_alta_automatica_expiracion` y `cancelar_alta_automatica_expiracion`) se agregaron en la copia como piezas vacías, con vistas que devuelven una respuesta vacía y sin control de sesión. DEP-07a (`solicitar_descuento_expiracion`) quedó como estaba, lanzando `NotImplementedError`. Las vistas anteriores del alta manual (`agregar_expiracion` y las que le siguen) no participan: son el paso 10.

Se corrieron las pruebas de la ventana, las de los puntos de contacto de descuentos y las del alta de producto de inventario (por CP-111).

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 36 |
| Pasaron | 0 |
| Fallaron | 35 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-111 | `test_alta_de_un_expirable_con_el_modulo_real` | FALLÓ | `AssertionError: assert [] == [('/descuento.../alta/', 302)]` |
| CP-423 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:alta_automatica_expiracion-get]` | FALLÓ | `assert 200 == 302` |
| CP-423 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_alta_automatica_expiracion-post]` | FALLÓ | `assert 200 == 302` |
| CP-423 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:cancelar_alta_automatica_expiracion-post]` | FALLÓ | `assert 200 == 302` |
| CP-424 | `test_con_el_permiso_devuelve_la_ventana_del_producto[empleado]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07a).` |
| CP-424 | `test_con_el_permiso_devuelve_la_ventana_del_producto[gerente]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07a).` |
| CP-424 | `test_sin_el_permiso_no_hay_ventana` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07a).` |
| CP-425 | `test_sin_el_permiso_de_alta` | FALLÓ | `AssertionError: assert 'no tiene acceso' in ''` |
| CP-426 | `test_la_ventana_muestra_el_producto_y_el_formulario_vacio` | FALLÓ | `AssertionError: assert ('latex interior 4 l' in '')` |
| CP-427 | `test_confirmar_registra_el_descuento` | FALLÓ | `apps.descuentos.models.DescPorExpiracion.DoesNotExist: DescPorExpiracion matching query does not exist.` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-429 | `test_valores_limite_validos[cambios0]` | FALLÓ | `assert False` |
| CP-429 | `test_valores_limite_validos[cambios1]` | FALLÓ | `assert False` |
| CP-429 | `test_valores_limite_validos[cambios2]` | FALLÓ | `assert False` |
| CP-429 | `test_valores_limite_validos[cambios3]` | FALLÓ | `assert False` |
| CP-430 | `test_cancelar_no_crea_el_descuento` | FALLÓ | `assert False` |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[cancelar]` | FALLÓ | `assert False` |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[confirmar]` | FALLÓ | `assert False` |
| CP-432 | `test_fraccionado_que_ya_tiene_descuento` | FALLÓ | `assert False` |
| CP-433 | `test_producto_que_no_admite_el_alta[con_descuento-ya tiene un descuento]` | FALLÓ | `assert 'ya tiene un descuento' in ''` |
| CP-433 | `test_producto_que_no_admite_el_alta[dado_de_baja-no existe]` | FALLÓ | `assert 'no existe' in ''` |
| CP-433 | `test_producto_que_no_admite_el_alta[inexistente-no existe]` | FALLÓ | `assert 'no existe' in ''` |
| CP-433 | `test_producto_que_no_admite_el_alta[no_expirable-no es expirable]` | FALLÓ | `assert 'no es expirable' in ''` |
| CP-434 | `test_falla_inesperada_al_registrar[empaquetado]` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...: False, ...}]` |
| CP-434 | `test_falla_inesperada_al_registrar[fraccionable]` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...: False, ...}]` |
| CP-435 | `test_con_stock_se_abre_la_carga_de_lotes` | OMITIDA | — |

Todos los casos del paso fallan por su regla, salvo CP-435 (la carga de lotes al crear el descuento de un producto con stock), que está omitida hasta el paso 11: la agregó el autor al revisar la implementación, para que esa regla quede registrada. Los demás casos de los tres archivos (los de los otros puntos de contacto y los del alta de producto, incluida la sección 11.1 de la corrección de DEP-07a) pasan.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_10.md`).
