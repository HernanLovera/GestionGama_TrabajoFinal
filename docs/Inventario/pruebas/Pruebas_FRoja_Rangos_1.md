# Pruebas — Fase roja (TDD) — Los números fuera de rango

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Inventario, descuentos y ventas: los números que se escriben, fuera del tope de la base |
| **Pruebas** | CP-1304 a CP-1307 (`apps/inventario/tests/test_vistas_alta_producto.py`, `test_vistas_modificar_producto.py`, `test_vistas_umbral.py`, `test_vistas_formula.py`); CP-1308 (`apps/inventario/tests/test_models.py`); CP-1309 (`apps/descuentos/tests/test_models.py`); CP-1310 (`apps/descuentos/tests/test_vistas_alta_manual_expiracion.py` y `test_vistas_modificar_expiracion.py`); CP-1311 y CP-1312 (`apps/ventas/tests/test_vistas_registro.py`) |
| **Documentos de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (D-699), [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (D-700), [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) (D-701), [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md) (D-702), [PRUEBAS_ventas_pantallas.md](../../Ventas/pruebas/PRUEBAS_ventas_pantallas.md) (D-703) |
| **Origen** | El autor encontró que un precio de compra de 31 cifras rompía la pantalla de la modificación. Una sonda en una copia mostró los demás casos (ver IMPL-131). |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest -k "FueraDeRango or Hasta4380"` de esos archivos, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 16 |
| Pasan | 0 |

## 2. Por qué fallan

| Pruebas | Por qué |
|---|---|
| CP-1304, CP-1305 (el precio) | Los formularios no limitan las cifras del precio de compra: con 9 cifras lo dejan pasar, y con 31 la cuenta del precio de venta se rompe (`InvalidOperation`). |
| CP-1304 (contenido, stock, umbral, reposición), CP-1305 (reposición), CP-1306, CP-1307 | Los formularios no tienen tope: el número pasa y el modelo lo rechaza con el mensaje genérico de Django, o (la ganancia gigante) sin ningún error en el formulario. |
| CP-1308 | El modelo informa el mensaje genérico ("Asegúrese de que no existan en total más de 10 dígitos") y, con el precio gigante, se rompe al calcular el precio de venta. |
| CP-1309, CP-1310 | No hay tope de 4.380 días: 4.381 se acepta. |
| CP-1311 | La cantidad no tiene tope: 1.000.000 pasa, la gigante rompe la pantalla, y una venta que pasa el máximo se deja cargar. |
| CP-1312 | Lo cargado alterado con una cantidad fuera de tope no se trata como alterado. |
