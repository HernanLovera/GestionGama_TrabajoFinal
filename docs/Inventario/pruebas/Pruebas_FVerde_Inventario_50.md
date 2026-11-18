# Pruebas — Fase verde 50 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de inventario: los casos de caja blanca (D-910) y el fraccionamiento de un producto dado de baja mientras tanto (D-911) |
| **Pruebas** | CP-1631 a CP-1635 (ver [Pruebas_FRoja_Inventario_48.md](Pruebas_FRoja_Inventario_48.md)) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_48.md](Pruebas_FRoja_Inventario_48.md) |
| **Cambios en el proyecto** | La corrección aprobada por el autor (16/11/2026): `ProductoEmpaquetado.fraccionar` lee también la baja con el producto bloqueado y rechaza si otro usuario lo dio de baja. Sin migraciones. Detalle en IMPL-159. |

---

## 1. Ejecución

No se corrió la suite completa (el autor la dejó a criterio: no hacía falta). Se corrieron todas las pruebas de inventario y las de los otros módulos que fraccionan o usan el fraccionamiento:

```
pytest apps/inventario apps/descuentos/tests/test_models.py apps/roles/tests/test_models.py
       apps/ventas/tests/test_cancelacion_automatica.py apps/ventas/tests/test_orden_pago.py
       apps/ventas/tests/test_registro.py apps/ventas/tests/test_reservas.py
```

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Inventario y los archivos de otros módulos que fraccionan | **1241** | **0** | 5 |

Las 5 omitidas son las de siempre: esperan el módulo de pedidos y las consultas automáticas de proveedores. Los hooks de pre-commit (black, ruff, bandit) pasan sobre el modelo y los tres archivos de pruebas.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado |
|---|---|---|
| CP-1631 | `test_vistas_fraccionar.py::TestCajaBlancaFraccionar::test_el_modelo_rechaza_la_cantidad_al_confirmar` | PASÓ |
| CP-1632 | `test_models.py::TestFraccionar::test_fraccionar_un_producto_que_otro_dio_de_baja_mientras_tanto` | PASÓ (fallaba en la fase roja 48) |
| CP-1633 | `test_vistas_fraccionar.py::TestCajaBlancaFraccionar::test_el_producto_se_dio_de_baja_al_confirmar` | PASÓ (fallaba en la fase roja 48) |
| CP-1634 | `test_vistas_alta_producto.py::TestCajaBlancaAlta::test_el_modelo_rechaza_el_codigo_al_registrar` | PASÓ |
| CP-1635 | `test_vistas_alta_producto.py::TestCajaBlancaAlta::test_el_precio_de_venta_superaria_el_maximo` | PASÓ |
