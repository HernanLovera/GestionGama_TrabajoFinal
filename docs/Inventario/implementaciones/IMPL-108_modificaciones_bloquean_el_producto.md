# IMPL-108: las modificaciones del producto bloquean el producto

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Corrección (anotada en el paso 10d de ventas): decisiones, pruebas, fase roja, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (09/11/2026): la solución (bloquear, releer y controlar la baja), las decisiones y los casos, la opción a para los errores generales en las pantallas, la implementación y los casos agregados por la mutación |
| **Decisiones** | D-530 a D-534 (en [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md)); D-535 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-1020 a CP-1028 y CP-1031 (modelo y admin) y CP-1029 y CP-1030 (pantallas), nuevos |
| **Documentación** | CU-01, CU-02, CU-04, CU-05, CU-23, CU-24, CU-26 |

---

## 1. Qué se resolvió

- **El problema:** la modificación del empaquetado, la de su umbral y la del fraccionado guardaban el producto entero, con el stock que tenía cuando se leyó.
  - Si mientras tanto una venta, una orden de Mercado Pago, una confirmación de reserva o un fraccionamiento cambiaba el stock, ese cambio se perdía.
  - Si el stock había subido (por ejemplo, una orden vencida devolvió unidades), `save()` lo tomaba como una disminución y descontaba lotes de más.
  - Si otro usuario daba de baja el producto mientras tanto, la modificación lo reactivaba.
- **El mismo problema** estaba en el recálculo de precios de la fórmula y en el admin de productos.
- **La corrección:** cada modificación hace todo en una transacción: bloquea el producto, lo vuelve a leer de la base y controla que siga activo. Recién después aplica los datos nuevos y guarda. Es lo mismo que ya hacían la baja, el fraccionamiento y la modificación del cliente.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-530 | Las modificaciones bloquean y releen el producto. Corrige la última oración de D-341. |
| D-531 | Un producto dado de baja mientras tanto: No se puede modificar: el producto está dado de baja. |
| D-532 | La fórmula bloquea los paquetes que recalcula, en el orden de su clave. |
| D-533 | El admin de productos guarda con las operaciones del modelo; un producto dado de baja solo se consulta; el alta no cambia. |
| D-534 | Cómo se prueba. |
| D-535 | Las pantallas de modificación y de umbral muestran el error general (opción a). |

**Además, el autor decidió:**
- si dos usuarios modifican los mismos datos a la vez, queda lo del último (como en clientes);
- en el admin, una modificación que cambia el umbral y otro dato deja dos entradas en el historial;
- si un producto se da de baja mientras se lo modifica desde el admin, el cambio se rechaza con la página de error del admin (como CP-1019 en clientes);
- para los errores generales en las pantallas, la opción a: las vistas los aceptan, como la del fraccionamiento, en lugar de cambiar el formato del error en el modelo;
- el mutante R02 (la fórmula sin el orden de la clave) queda como sobreviviente explicado.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 18 pruebas: 17 fallan y 1 pasa (la venta ya esperaba a la modificación). | [Pruebas_FRoja_Inventario_44.md](../pruebas/Pruebas_FRoja_Inventario_44.md) |
| Implementación | Verificada en una copia. Las pantallas daban un error 500 con el error general: D-535 suponía mal que ya lo mostraban. Se corrigió con la opción a. | — |
| Fase verde | **2351 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Inventario_45.md](../pruebas/Pruebas_FVerde_Inventario_45.md) |
| Mutación | **17 de 22.** 4 huecos (el umbral y el fraccionado sin bloquear; el alta desde el admin) y 1 que no se puede probar de forma confiable. | [Pruebas_Mutacion_Inventario_27.md](../pruebas/Pruebas_Mutacion_Inventario_27.md) |
| Cierre | Un paso nuevo en CP-1024 y en CP-1025; CP-1031, nuevo. Cada prueba falla con su mutante. | [Pruebas_Mutacion_Inventario_28.md](../pruebas/Pruebas_Mutacion_Inventario_28.md) |
| Fase verde | **2354 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Inventario_46.md](../pruebas/Pruebas_FVerde_Inventario_46.md) |
| Mutación | **21 de 22**; el que sobrevive, explicado. | [Pruebas_Mutacion_Inventario_28.md](../pruebas/Pruebas_Mutacion_Inventario_28.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `ProductoEmpaquetado.modificar`, `modificar_umbral` y `ProductoFraccionado.modificar` bloquean el producto, lo releen y rechazan uno dado de baja, en una transacción (la del fraccionado antes no tenía). `FormulaCalculo.recalcular_precios` bloquea los paquetes en el orden de su clave. |
| `apps/inventario/admin.py` | Los admin del empaquetado y del fraccionado: un producto dado de baja solo se consulta, y la modificación usa las operaciones del modelo. El alta guarda como antes. |
| `apps/inventario/views/productos.py` y `views/umbral.py` | Aceptan también los errores generales del modelo, como la vista del fraccionamiento. |
| Pruebas | **Nuevo:** `apps/inventario/tests/test_admin.py`. **Secciones nuevas:** la 23 de `test_models.py` y la 24 de `test_vistas_modificar_producto.py` y `test_vistas_umbral.py`. Ninguna prueba anterior cambió. |

No hay funciones, clases, constantes ni cambios en la base de datos nuevos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: modificar un producto, su umbral y un fraccionado desde las pantallas; en el admin, comprobar que un producto dado de baja solo se consulta y que el alta y la modificación funcionan. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_d530`.
- **El orden en la fórmula (R02)** no se puede probar de forma confiable. Se mantiene como en la venta y el fraccionamiento.
- **Siguiente:** el módulo de rol de usuario y después el de usuario.
