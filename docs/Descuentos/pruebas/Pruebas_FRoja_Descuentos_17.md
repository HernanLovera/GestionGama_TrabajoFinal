# Pruebas — Fase roja 17 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11c-2, la propuesta de lotes al fraccionar (CU-91, secuencia alternativa 1); y la pantalla de fraccionar del inventario |
| **Pruebas** | CP-483 a CP-489, en `test_servicios.py` y `test_vistas_lotes.py` (descuentos); CP-490 a CP-492 (nuevos) y CP-268 (activado), en `apps/inventario/tests/test_vistas_fraccionar.py` |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 18; D-256 a D-258) y [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) (sección 17; D-259) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_15.md](Pruebas_FVerde_Descuentos_15.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

En una copia del proyecto se agregaron como piezas vacías las direcciones `propuesta_lotes` y `aceptar_propuesta`, que responden una página vacía, y la importación de DEP-07b en la pantalla de fraccionar, que no la usa. DEP-07b queda como estaba: ignora la propuesta y devuelve la carga automática. La pantalla de fraccionar recarga siempre. Corren las pruebas de los tres archivos tocados.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 20 |
| Pasaron | 4 |
| Fallaron | 16 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-268 | `test_la_propuesta_de_lotes_abre_la_carga_de_lotes` | FALLÓ | `assert 200 == 302` |
| CP-483 | `test_con_una_propuesta_lleva_a_la_ventana_de_la_propuesta` | FALLÓ | `AssertionError: assert '/descuentos/...lotes/cargar/' == '/descuentos/...es/propuesta/'` |
| CP-483 | `test_sin_propuesta_lleva_a_la_carga` | PASÓ | — |
| CP-484 | `test_la_ventana_de_la_propuesta` | FALLÓ | `assert 'lotes propuestos para vto cemento suelto' in ' <div class="modal-fondo"> <div class="modal-caja modal-caja-angos…` |
| CP-485 | `test_aceptar_una_propuesta_que_carga_todo[misma_fecha]` | FALLÓ | `AssertionError: assert [(Decimal('37...026, 12, 21))] == [(Decimal('87...026, 12, 21))]` |
| CP-485 | `test_aceptar_una_propuesta_que_carga_todo[otra_fecha]` | FALLÓ | `AssertionError: assert [(Decimal('37...026, 12, 21))] == [(Decimal('50...026, 12, 21))]` |
| CP-486 | `test_aceptar_una_propuesta_que_no_carga_todo` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-487 | `test_cargar_a_mano` | FALLÓ | `assert 'vuelva a abrir' in ''` |
| CP-488 | `test_acceso_a_la_propuesta[dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-488 | `test_acceso_a_la_propuesta[sin_permiso]` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-488 | `test_acceso_a_la_propuesta[sin_propuesta]` | FALLÓ | `assert 'vuelva a abrir' in ''` |
| CP-488 | `test_acceso_a_la_propuesta[sin_sesion]` | FALLÓ | `assert None == '/login/?sesion_vencida=1'` |
| CP-489 | `test_falla_inesperada_al_aceptar` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...: False, ...}]` |
| CP-490 | `test_si_el_fraccionado_tiene_descuento_se_pide_la_carga_de_lotes[con_propuesta]` | FALLÓ | `AssertionError: Expected 'solicitar_carga_de_lotes' to have been called once. Called 0 times.` |
| CP-490 | `test_si_el_fraccionado_tiene_descuento_se_pide_la_carga_de_lotes[sin_propuesta]` | FALLÓ | `AssertionError: Expected 'solicitar_carga_de_lotes' to have been called once. Called 0 times.` |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[fraccionamiento_fallido]` | PASÓ | — |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[no_expirable]` | PASÓ | — |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[sin_carga]` | FALLÓ | `AssertionError: Expected 'solicitar_carga_de_lotes' to have been called once. Called 0 times.` |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[sin_descuento]` | PASÓ | — |
| CP-492 | `test_falla_de_descuentos_al_pedir_la_carga` | FALLÓ | `assert 'no se pudo solicitar la carga de lotes de &quot;caja de clavos 2 pulgadas - a granel&quot;' in '\n<!doctype html…` |

Todas las fallas se deben a la regla nueva. CP-483 falla porque DEP-07b no lleva a la ventana de la propuesta. CP-484 a CP-489 fallan porque esa ventana y "Aceptar" están vacíos: no muestran la propuesta, no la guardan, no controlan la sesión, el permiso ni el descuento, y "Cargar a mano" no la descarta. CP-490 a CP-492 fallan porque la pantalla de fraccionar no pide la carga de lotes, y CP-268 porque, sin ese pedido, recarga en lugar de abrir la propuesta.

Pasan los casos de lo que ya funcionaba o "no ocurre": DEP-07b sin propuesta (CP-483) y la pantalla de fraccionar cuando no corresponde pedir la carga (CP-491: no expirable, sin descuento en el fraccionado, fraccionamiento fallido). Sus reglas se verifican además con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_16.md`).
