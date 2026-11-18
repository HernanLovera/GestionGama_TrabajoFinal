# Pruebas — Fase roja 12 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 10, alta manual del descuento por expiración (CU-119) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_alta_manual_expiracion.py` (CP-436 a CP-447) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 15) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_10.md](Pruebas_FVerde_Descuentos_10.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

El alta manual ya tenía una implementación anterior (búsqueda con sugerencias y confirmación en dos pasos). Para ver cada prueba fallar por su regla, en una copia se vaciaron sus vistas `agregar_expiracion` y `aplicar_expiracion` (incluido su control de sesión): devuelven una respuesta vacía. La pestaña por expiración se dejó como estaba, con su botón "Agregar desc." visible siempre.

Durante la ejecución apareció un error de la propia prueba: la ayuda `formulario(producto, ...)` chocaba con el caso de CP-443 que deja vacío el campo `producto`. Se renombró su parámetro a `elegido`, sin cambiar lo que verifica la prueba, y la ejecución se repitió.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 31 |
| Pasaron | 1 |
| Fallaron | 29 |
| Omitidos | 1 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-436 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:agregar_expiracion-get]` | FALLÓ | `assert 200 == 302` |
| CP-436 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_expiracion-post]` | FALLÓ | `assert 200 == 302` |
| CP-437 | `test_boton_de_alta_segun_el_permiso[False]` | FALLÓ | `assert ('/descuentos/expiracion/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema=…` |
| CP-437 | `test_boton_de_alta_segun_el_permiso[True]` | PASÓ | — |
| CP-438 | `test_sin_el_permiso_de_alta` | FALLÓ | `AssertionError: assert 'no tiene acceso' in ''` |
| CP-439 | `test_la_ventana_ofrece_solo_los_productos_admitidos` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-440 | `test_sin_productos_admitidos` | FALLÓ | `AssertionError: assert 'no hay productos expirables sin descuento por expiración' in ''` |
| CP-441 | `test_confirmar_registra_el_descuento` | FALLÓ | `apps.descuentos.models.DescPorExpiracion.DoesNotExist: DescPorExpiracion matching query does not exist.` |
| CP-442 | `test_un_producto_con_su_descuento_dado_de_baja_admite_otro` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-producto]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios11-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-444 | `test_valores_limite_validos[cambios0]` | FALLÓ | `assert False` |
| CP-444 | `test_valores_limite_validos[cambios1]` | FALLÓ | `assert False` |
| CP-444 | `test_valores_limite_validos[cambios2]` | FALLÓ | `assert False` |
| CP-444 | `test_valores_limite_validos[cambios3]` | FALLÓ | `assert False` |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[con_descuento]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[dado_de_baja]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[inexistente]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[no_expirable]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-446 | `test_falla_inesperada_al_registrar` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...: False, ...}]` |
| CP-447 | `test_con_stock_se_abre_la_carga_de_lotes` | OMITIDA | — |

El caso que pasa lo hace sin la implementación nueva: el botón con el permiso (CP-437, la pantalla lo mostraba siempre; el caso sin el permiso sí falla). CP-447 (la carga de lotes al crear el descuento de un producto con stock) está omitida hasta el paso 11.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_11.md`).
