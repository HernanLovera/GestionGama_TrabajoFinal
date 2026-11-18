# Pruebas — Fase roja 48 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de inventario: los casos de caja blanca (D-910) y el fraccionamiento de un producto dado de baja mientras tanto (D-911) |
| **Pruebas** | `apps/inventario/tests/test_models.py` (CP-1632), `apps/inventario/tests/test_vistas_fraccionar.py` sección 27 (CP-1631, CP-1633) y `apps/inventario/tests/test_vistas_alta_producto.py` sección 27 (CP-1634, CP-1635) |
| **Documentos de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (sección 28 y el análisis de la sección 9), [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 27) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos, aprobados por el autor (16/11/2026). El código del sistema todavía no cambia. |

---

## 1. Ejecución

En el proyecto, solo las cinco pruebas nuevas:

| CP | Prueba | Resultado | Por qué |
|---|---|---|---|
| CP-1631 | `TestCajaBlancaFraccionar::test_el_modelo_rechaza_la_cantidad_al_confirmar` | PASÓ | El comportamiento ya existía; nada lo probaba (camino sin recorrer) |
| CP-1632 | `TestFraccionar::test_fraccionar_un_producto_que_otro_dio_de_baja_mientras_tanto` | FALLÓ (esperado) | `DID NOT RAISE ValidationError`: fracciona el producto dado de baja (el defecto de D-911) |
| CP-1633 | `TestCajaBlancaFraccionar::test_el_producto_se_dio_de_baja_al_confirmar` | FALLÓ (esperado) | La pantalla se recarga como si se hubiera fraccionado (`HX-Refresh`) |
| CP-1634 | `TestCajaBlancaAlta::test_el_modelo_rechaza_el_codigo_al_registrar` | PASÓ | El comportamiento ya existía; nada lo probaba |
| CP-1635 | `TestCajaBlancaAlta::test_el_precio_de_venta_superaria_el_maximo` | PASÓ | El comportamiento ya existía; nada lo probaba |

**2 fallan, 3 pasan.** Las que fallan son las del defecto: el modelo controla la baja con el producto que leyó antes y, si otro usuario lo dio de baja en el medio, fracciona igual y deja al paquete activo de nuevo.

## 2. Las que pasan detectan un error

Como pasan sin cambiar el código, se verificó en una copia que cada una detecte un mutante de la rama que cubre:

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| F1a | La vista de fraccionar muestra el error del modelo arriba, no en su campo | CP-1631 |
| F1b | La vista de fraccionar no maneja el rechazo del modelo | CP-1631 |
| A1 | El alta muestra los errores del modelo arriba, no en su campo | CP-1634 |
| A2 | El formulario del alta no controla el precio de venta máximo | CP-1635 |
