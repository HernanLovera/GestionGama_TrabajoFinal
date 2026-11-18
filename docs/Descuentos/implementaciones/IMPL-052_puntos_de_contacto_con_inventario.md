# IMPL-052: puntos de contacto de descuentos con inventario (paso 2)

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos (puntos de contacto y modelo); inventario (integraciones activadas) |
| **Tipo de cambio** | Pruebas nuevas, integraciones activadas, fases rojas, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/10/2026): decisiones, pruebas, implementación, cambio en el control del producto y caso agregado por la mutación |
| **Decisiones** | D-169 a D-178 (en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)) |
| **Pruebas** | CP-338 a CP-351 (19 casos) y las integraciones de inventario CP-109, CP-124 y CP-127 (6 casos) |
| **Documentación** | CU-03 (paso 2 y postcondición), CU-06 paso 3, CU-25, CU-91, CU-93; RNF-04, RNF-05; DEP-04, DEP-07c, DEP-07d, DEP-10 ([Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md)) |

---

## 1. Qué se resolvió

El paso 2 del plan del módulo: los puntos de contacto que inventario usa y que solo necesitan el modelo de descuentos. Hasta ahora lanzaban `NotImplementedError` (D-39), y la baja, el fraccionamiento y la disminución de stock de un producto expirable no funcionaban en el sistema real.

| Punto de contacto | Qué hace |
|---|---|
| DEP-04 `quitar_de_descuentos` | Da de baja el descuento por expiración del producto (conservando sus lotes). Los descuentos por plazo no se modifican: conservan al producto, que ya no los recibe. |
| DEP-07d `descontar_unidades_de_lotes` | Descuenta las unidades de los lotes, desde el que vence primero; si hay menos cargadas, descuenta lo cargado. Devuelve los lotes descontados. |
| DEP-07c `descontar_lotes_por_fraccionamiento` | Descuenta los paquetes fraccionados de los lotes del paquete y arma la propuesta de lotes del fraccionado (`None` sin descuento del fraccionado; `[]` para carga manual). |
| DEP-10 `descuentos_del_producto` | Los nombres de los descuentos que no están dados de baja: los de plazo por nombre y después el de expiración. |

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas (D-169 a D-178). Las principales: la baja del producto no rompe su asociación con los descuentos por plazo, que lo muestran tachado (D-169); a un producto dado de baja no se le aplica ningún descuento (D-170); con menos unidades cargadas que las descontadas, se descuenta lo cargado (D-172); los descuentos dados de baja no cuentan para ningún punto de contacto (D-175); las integraciones de inventario se activan con los dos módulos reales (D-176).

En la implementación el autor además aprobó:

- **D-177.** El producto de un descuento dado de baja no se controla al guardarlo. CP-109 mostró que la baja de un producto con descuento por expiración fallaba: inventario marca el producto antes de avisar a descuentos, y `DescPorExpiracion.clean()` rechazaba guardar el descuento con un producto dado de baja. Se agregó a CP-338 el caso con el producto ya marcado.
- **D-178.** DEP-07d devuelve los lotes descontados (el contrato decía "nada"), para que DEP-07c lo reutilice.
- Las importaciones del modelo, dentro de cada función de `servicios.py`: inventario importa `servicios.py` y el modelo de descuentos importa inventario.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 14 CP nuevos y 3 integraciones activadas, con su documento, el contrato de las dependencias y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md) |
| Fase roja | En el proyecto, **22 de 22 fallan por su regla**; los dos casos agregados después fallan en copias. | [Pruebas_FRoja_Descuentos_4.md](../pruebas/Pruebas_FRoja_Descuentos_4.md) |
| Implementación | Verificada en una copia y aprobada con el cambio de D-177. | — |
| Fase verde | **844 pasan, 0 fallan, 9 omitidas** (antes 15: se activaron CP-109, CP-124 y CP-127). | [Pruebas_FVerde_Descuentos_3.md](../pruebas/Pruebas_FVerde_Descuentos_3.md) |
| Mutación | 15 mutaciones, 15 detectadas después de agregar a CP-349 el descuento por expiración dado de baja (hallazgo M11, aprobado por el autor). | [Pruebas_Mutacion_Descuentos_3.md](../pruebas/Pruebas_Mutacion_Descuentos_3.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/servicios.py` | DEP-04, DEP-07c, DEP-07d y DEP-10 implementados; docstrings de los puntos de contacto sin referencias a la documentación. DEP-07a y DEP-07b siguen sin implementar (los resuelven las pantallas de descuentos). Las funciones anteriores de ese archivo, que usa ventas, no se tocaron. |
| `apps/descuentos/models.py` | `Descuento.porcentaje_vigente` devuelve 0 para un producto dado de baja; `DescPorExpiracion.clean()` no controla el producto de un descuento dado de baja. |
| `apps/descuentos/tests/test_servicios.py` | Nuevo: CP-338 a CP-350. |
| `apps/descuentos/tests/test_models.py` | CP-351. |
| `apps/inventario/tests/test_models.py` | CP-109, CP-124 y CP-127, activadas como integraciones reales (antes omitidas). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) sobre los archivos modificados | Pasan. |
| `pytest --create-db` | **844 pasan, 0 fallan, 9 omitidas** (fase verde 3). |

## 6. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md) (CP-338 a CP-351) y de [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (CP-109, CP-124 y CP-127) se completaron a partir de la fase verde 3: todos aprobados.

## 7. Próximo paso

El paso 3 del plan del módulo.
