# Pruebas — Fase verde 3 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de ventas: paso 2, armar y registrar la venta |
| **Pruebas** | Todas las del proyecto; detalle de CP-605 a CP-627 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_6.md](Pruebas_FRoja_Ventas_6.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-082, D-330 a D-338): `repartir_en_descuentos` en `apps/descuentos/servicios.py`, sin las tres funciones anteriores; `Venta.armar` y `Venta.registrar` en `apps/ventas/models.py`; se borraron `views.py`, `urls.py` y las plantillas anteriores de ventas. Se aplicaron juntas. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1634** |
| Pasaron (`.`) | **1627** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura total del proyecto: 99 %; de `apps/descuentos/servicios.py`, 100 %; de `apps/ventas/models.py`, 98 % (solo quedan sin ejecutar los `__str__`).

## 2. Casos de CP-605 a CP-627

| CP | Prueba | Resultado |
|---|---|---|
| CP-605 | `TestArmarLaVenta::test_arma_los_items_y_los_importes` | PASÓ |
| CP-605 | `TestArmarLaVenta::test_no_guarda_nada` | PASÓ |
| CP-606 | `TestArmarLaVenta::test_un_producto_cargado_dos_veces_se_suma` | PASÓ |
| CP-607 | `TestArmarLaVenta::test_un_producto_con_distintos_descuentos_se_parte` | PASÓ |
| CP-608 | `TestArmarLaVenta::test_sin_productos_no_se_arma` | PASÓ |
| CP-608 | `TestArmarLaVenta::test_sin_productos_no_se_registra` | PASÓ |
| CP-609 | `TestArmarLaVenta::test_un_codigo_que_no_existe` | PASÓ |
| CP-609 | `TestArmarLaVenta::test_un_producto_dado_de_baja` | PASÓ |
| CP-610 | `TestArmarLaVenta::test_un_producto_sin_precio_de_venta` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_invalidas[CAB001F-1.5]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_invalidas[CEM001-1.5]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_invalidas[CEM001F-2.555]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_invalidas[TOR001--1]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_invalidas[TOR001-0]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_invalidas[TOR001-1.5]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_validas[CEM001-1]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_validas[CEM001F-0.01]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_validas[CEM001F-2.55]` | PASÓ |
| CP-611 | `TestArmarLaVenta::test_cantidades_validas[TOR001-1]` | PASÓ |
| CP-612 | `TestArmarLaVenta::test_mas_que_el_stock[CEM001F-50.01-50]` | PASÓ |
| CP-612 | `TestArmarLaVenta::test_mas_que_el_stock[TOR001-41-40]` | PASÓ |
| CP-612 | `TestArmarLaVenta::test_todo_el_stock[CEM001F-50]` | PASÓ |
| CP-612 | `TestArmarLaVenta::test_todo_el_stock[TOR001-40]` | PASÓ |
| CP-613 | `TestArmarLaVenta::test_informa_todos_los_errores_a_la_vez` | PASÓ |
| CP-614 | `TestArmarLaVenta::test_elimina_los_lotes_vencidos_antes_de_armar` | PASÓ |
| CP-615 | `TestRegistrarLaVenta::test_descuenta_el_stock_de_cada_producto` | PASÓ |
| CP-615 | `TestRegistrarLaVenta::test_registra_la_venta` | PASÓ |
| CP-616 | `TestRegistrarLaVenta::test_lo_registrado_no_cambia` | PASÓ |
| CP-617 | `TestRegistrarLaVenta::test_codigos_correlativos` | PASÓ |
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_invalidos[-None-metodo_de_pago]` | PASÓ |
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_invalidos[Efectivo-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-comentario]` | PASÓ |
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_invalidos[Tarjeta-None-metodo_de_pago]` | PASÓ |
| CP-618 | `TestRegistrarLaVenta::test_metodo_y_comentario_validos` | PASÓ |
| CP-619 | `TestRegistrarLaVenta::test_un_total_menor_al_costo_es_perdida` | PASÓ |
| CP-620 | `TestRegistrarLaVenta::test_el_costo_se_redondea_al_final` | PASÓ |
| CP-621 | `TestRegistrarLaVenta::test_descuenta_los_lotes_desde_el_que_vence_primero` | PASÓ |
| CP-622 | `TestRegistrarLaVenta::test_bajo_el_umbral_inicia_la_reposicion` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_si_algo_cambio_no_se_registra[desactivar_primavera]` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_si_algo_cambio_no_se_registra[formula]` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_si_algo_cambio_no_se_registra[nombre]` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_si_algo_cambio_no_se_registra[nuevo_plazo_mayor]` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_si_algo_cambio_no_se_registra[otro_descuento_igual]` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_si_algo_cambio_no_se_registra[precio_de_compra]` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_sin_stock_suficiente_no_se_registra` | PASÓ |
| CP-623 | `TestRegistrarLaVenta::test_un_producto_dado_de_baja_no_se_registra` | PASÓ |
| CP-624 | `TestRegistrarLaVenta::test_se_compara_cada_item[cantidad]` | PASÓ |
| CP-624 | `TestRegistrarLaVenta::test_se_compara_cada_item[precio_unitario]` | PASÓ |
| CP-625 | `TestRegistrarLaVenta::test_un_lote_que_vence_entre_el_armado_y_el_registro` | PASÓ |
| CP-626 | `TestRegistrosSimultaneos::test_dos_ventas_toman_codigos_distintos` | PASÓ |
| CP-627 | `TestRegistrosSimultaneos::test_dos_ventas_de_la_ultima_unidad` | PASÓ |

**Interpretación.** Los 50 casos pasan, incluidos todos los que fallaban en la fase roja. Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto no cambió.
