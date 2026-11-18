# Pruebas — Fase roja 20 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 14, baja de descuento por expiración (CU-93) y lotes de un descuento dado de baja (D-269) |
| **Pruebas** | `apps/descuentos/tests/test_models.py` (CP-507 a CP-510) y `apps/descuentos/tests/test_vistas_baja_expiracion.py` (CP-511 a CP-519) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (sección 19; D-269) y [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 20; D-270 a D-274) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_18.md](Pruebas_FVerde_Descuentos_18.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

En una copia del proyecto se agregaron como piezas vacías las direcciones nuevas `baja_expiracion` y `aplicar_baja_expiracion`, que responden una página vacía. La baja anterior (`eliminar_expiracion`) y el modelo quedan como estaban. Corren las pruebas del modelo y las de la pantalla de baja.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 24 |
| Pasaron | 7 |
| Fallaron | 17 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-507 | `test_un_lote_vencido_no_se_elimina_ni_descuenta_stock` | FALLÓ | `AssertionError: assert [(Decimal('20...026, 12, 17))] == [(Decimal('10...026, 12, 17))]` |
| CP-508 | `test_sus_lotes_no_se_descuentan` | FALLÓ | `AssertionError: assert [(datetime.da...Decimal('5'))] == []` |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[aplicar]` | PASÓ | — |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[cargar]` | PASÓ | — |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[fraccionar]` | PASÓ | — |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[precio]` | PASÓ | — |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[vender]` | PASÓ | — |
| CP-510 | `test_un_descuento_nuevo_del_producto_no_cuenta_sus_lotes` | PASÓ | — |
| CP-511 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_baja_expiracion-post]` | FALLÓ | `assert 200 == 302` |
| CP-511 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:baja_expiracion-get]` | FALLÓ | `assert 200 == 302` |
| CP-512 | `test_boton_de_baja_segun_el_permiso[False]` | PASÓ | — |
| CP-512 | `test_boton_de_baja_segun_el_permiso[True]` | FALLÓ | `assert ('/descuentos/expiracion/109/baja/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema…` |
| CP-513 | `test_sin_el_permiso_de_baja` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-514 | `test_pedir_la_baja_muestra_la_confirmacion` | FALLÓ | `AssertionError: assert 'está seguro de que quiere dar de baja el descuento &quot;vencimiento latex&quot;' in ''` |
| CP-515 | `test_confirmar_da_de_baja_el_descuento` | FALLÓ | `assert None == 'true'` |
| CP-516 | `test_un_descuento_inactivo_tambien_se_da_de_baja` | FALLÓ | `assert False` |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:aplicar_baja_expiracion-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:aplicar_baja_expiracion-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:aplicar_baja_expiracion-por_plazo]` | FALLÓ | `assert 'no existe' in ''` |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:baja_expiracion-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:baja_expiracion-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:baja_expiracion-por_plazo]` | FALLÓ | `assert 'no existe' in ''` |
| CP-518 | `test_falla_inesperada_al_dar_de_baja` | FALLÓ | `assert None == 'true'` |
| CP-519 | `test_despues_de_la_baja_sus_lotes_no_cuentan` | FALLÓ | `KeyError: 'form'` |

Todas las fallas se deben a la regla del caso. En el modelo, CP-507 y CP-508 muestran los dos puntos débiles de los lotes de un descuento dado de baja: al vencerse, el lote se elimina y descuenta stock, y sus lotes se pueden descontar. En la pantalla, CP-511 a CP-519 fallan porque las vistas vacías no piden la sesión ni el permiso, no muestran la confirmación, no dan de baja, no anuncian ni informan.

Pasan CP-509 y CP-510, que comprueban que el resto del sistema ya ignora los lotes de un descuento dado de baja (quedan como pruebas de esa regla), y el botón de baja sin el permiso (CP-512), que no aparece porque la pestaña todavía no tiene el botón nuevo. Sus reglas se verifican además con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_19.md`).
