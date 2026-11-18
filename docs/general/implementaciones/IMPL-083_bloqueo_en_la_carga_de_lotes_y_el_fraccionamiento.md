# IMPL-083: bloqueo en la carga de lotes y el fraccionamiento

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulos** | Gestión de descuentos (carga de lotes) y gestión de inventario (fraccionamiento), frente a la venta |
| **Tipo de cambio** | Corrección acordada al cerrar el paso 2 de ventas (IMPL-082): pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026): decisiones, pruebas e implementación |
| **Decisiones** | D-340 y D-342 (en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md)); D-341 (en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)) |
| **Pruebas** | CP-629 a CP-631 (descuentos, sección 25) y CP-632 a CP-636 (inventario, sección 21) |
| **Documentación** | CU-25, CO-29; CU-91, CO-106; CU-76; RNF-05 |

---

## 1. Qué se resolvió

La venta es la operación que bloquea los productos que vende (D-332). Otras dos operaciones que dependen del stock no los bloqueaban, y trabajaban con el stock que habían leído antes:

- **Carga de lotes.** Con LAT004 en 30 unidades, si se confirmaba una carga de 30 mientras se registraba una venta de 5, los lotes quedaban sumando 30 con el stock en 25.
- **Fraccionamiento.** Con la bolsa CEM001 en 10, si se fraccionaban 2 mientras se registraba la venta de 1, la bolsa quedaba en 8 en lugar de 7: se perdía la venta. Lo mismo con el fraccionado, del lado que suma.

Ahora las dos operaciones bloquean los productos al empezar y leen su stock de la base. Si hay una venta en curso, esperan a que termine y parten del stock que dejó; si son ellas las que están en curso, la venta espera.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-340 | `asociar_lotes` bloquea el producto, lee su stock de la base y recién entonces valida, compara y reemplaza los lotes, en una sola transacción. |
| D-341 | `fraccionar` bloquea el paquete y su fraccionado, en el orden de su clave como la venta, lee el stock de los dos de la base y recién entonces controla la cantidad, descuenta, suma y ajusta los lotes. |
| D-342 | Los lotes vencidos que elimina la tarea diaria no se corrigen: corre a las 00:00, con el negocio cerrado. |

Revisados y descartados: la modificación del producto no cambia el stock (solo se carga en el alta), así que no puede pisar una venta.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 7 de los 8 casos nuevos fallan, cada uno por lo que corrige su decisión. CP-635 (la venta espera a un fraccionamiento en curso) ya pasaba: guardar el paquete deja su fila tomada en PostgreSQL. Se mantiene como protección. | [Pruebas_FRoja_Descuentos_24.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_24.md), [Pruebas_FRoja_Inventario_41.md](../../Inventario/pruebas/Pruebas_FRoja_Inventario_41.md) |
| Implementación | Verificada en una copia (1636 pasan) y aprobada. | — |
| Fase verde | **1636 pasan, 0 fallan, 7 omitidas.** | [Pruebas_FVerde_Descuentos_23.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_23.md), [Pruebas_FVerde_Inventario_42.md](../../Inventario/pruebas/Pruebas_FVerde_Inventario_42.md) |
| Mutación | Descuentos: 3 de 3 detectadas. Inventario: 9 de 11; sobreviven F07 y F08 (el orden de los bloqueos, que evita que dos operaciones simultáneas se esperen entre sí y no se puede provocar de forma segura en una prueba). | [Pruebas_Mutacion_Descuentos_23.md](../../Descuentos/pruebas/Pruebas_Mutacion_Descuentos_23.md), [Pruebas_Mutacion_Inventario_24.md](../../Inventario/pruebas/Pruebas_Mutacion_Inventario_24.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/models.py` | `asociar_lotes`: toda la operación dentro de la transacción; el producto se obtiene con `Producto.objects.select_for_update().get(pk=self.producto_id).obtener_inst_hija`, en lugar del que el descuento tenía en memoria. Importa `Producto` de inventario. |
| `apps/inventario/models.py` | `fraccionar`: al empezar la transacción bloquea el paquete y su fraccionado (`select_for_update`, ordenados por clave) y con la misma consulta toma el stock de los dos; `descontar_stock` controla la cantidad contra ese stock. |
| Pruebas | `apps/descuentos/tests/test_models.py` (clase nueva `TestCargaDeLotesConVentas`) y `apps/inventario/tests/test_models.py` (clase nueva `TestFraccionamientosConVentas`). Las dos usan `en_otra_conexion` de las pruebas del registro de la venta. |
| Documentación | D-340 a D-342, las secciones nuevas y la trazabilidad. Se corrigió además un error del texto de CP-627 en el documento de ventas. |

Sin métodos, helpers ni constantes nuevos en el código. Sin cambios en la base de datos: no hay migraciones.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1636 pasan, 0 fallan, 7 omitidas.** |
| Base real | No aplica: no hay migraciones. |
| Verificación manual | No cambia ninguna pantalla. Si se quiere probar a mano: con la ventana de carga de lotes abierta, registrar una venta del producto (cuando exista la pantalla, paso 7) y confirmar la carga: se rechaza informando el stock nuevo. |
