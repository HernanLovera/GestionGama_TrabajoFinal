# IMPL-077: historial de cambios del producto (CU-121)

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario (modelo, migración y admin) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación; migración de la base de desarrollo |
| **Aprobado por** | Autor del proyecto (25/10/2026): decisiones, pruebas, implementación, admin del historial y nuevo poblado de la base |
| **Decisiones** | D-282 a D-288 (en [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md)) |
| **Pruebas** | CP-537 a CP-550, en `apps/inventario/tests/test_historial.py` |
| **Documentación** | CU-01, CU-02, CU-04, CU-05, CU-23 a CU-26, CU-40, CU-121; MR `HistorialProducto` |

---

## 1. Qué se resolvió

El autor agregó CU-121, "Registrar en historial (Producto)". Cada vez que se da de alta un producto o cambia alguno de sus datos, el sistema registra su estado en el historial. CU-121 no tiene contrato ni DSD, porque lo inicia el sistema; las pruebas salen del CU y de las decisiones. La pantalla para ver el historial (CU-120) queda para el paso siguiente.

## 2. Decisiones del autor

- **D-282. Qué guarda cada entrada:**
  - **Siempre:** el estado del producto después del cambio, con la fecha y la hora.
  - **Clasificaciones:** se guardan por su nombre.
  - **En el empaquetado:** además, el precio de compra, el umbral y la reposición.
  - **No se guarda:** el usuario, porque lo registra la auditoría.
  - **Dónde se registra:** en el modelo del producto, así lo genera cualquier operación, también las futuras.
- **D-283. Qué genera una entrada:** el alta y los cambios en esos datos. El stock, el estado de stock, la baja y una modificación sin cambios no generan entradas.
- **D-284. Lo que hereda el fraccionado:** si cambian las clasificaciones o el precio de venta del paquete, también se registra el fraccionado.
- **D-285.** Modificar la fórmula registra los productos cuyo precio de venta cambió.
- **D-286.** Si falla el registro, el alta o el cambio no se guardan.
- **D-287. Al dar de baja,** las entradas se conservan. Solo se borran al borrar el producto, cosa que hace únicamente `poblar_inventario --limpiar`. Después de implementar se vuelve a poblar la base.
- **D-288. Admin:** el historial se puede consultar desde el admin, pero no editar.

En "Cambios a realizar en la documentación del TF" se agregan cuatro filas:

- en el modelo relacional, la tilde de `cant_reposición`;
- en RNF-13, que la condición de verificación hable de actualizar los precios del catálogo anterior, no los de los productos;
- en CU-121, dos errores de redacción;
- en CU-120 y CU-121, el campo "Requisitos asociados" vacío.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 14 CP nuevos con su documentación (CP-550, el del admin, se agregó con la aprobación del admin). Aprobados por el autor. | [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md), sección 20 |
| Fase roja | En una copia, con el modelo `HistorialProducto` como pieza vacía (sin registro ni admin): **fallan los 19 casos**. | [Pruebas_FRoja_Inventario_37.md](../pruebas/Pruebas_FRoja_Inventario_37.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1257 pasan, 0 fallan, 7 omitidas**. | [Pruebas_FVerde_Inventario_38.md](../pruebas/Pruebas_FVerde_Inventario_38.md) |
| Mutación | 11 mutaciones, 11 detectadas, cada una por un caso de su regla. | [Pruebas_Mutacion_Inventario_20.md](../pruebas/Pruebas_Mutacion_Inventario_20.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | Ver el detalle debajo de la tabla. |
| `apps/inventario/migrations/0006_historial_producto.py` | Crea la tabla del historial. |
| `apps/inventario/admin.py` | El admin del historial: lista, filtro por tipo, búsqueda por código o nombre y jerarquía por fecha. No se puede agregar, modificar ni borrar. |
| Pruebas | Nuevo: `apps/inventario/tests/test_historial.py`. |

En `apps/inventario/models.py`:

- **Modelo `HistorialProducto`:** tiene los campos del modelo relacional y se borra junto con su producto.
- **Método `registrar_en_historial()` en `Producto`** (aprobado por el autor): arma el estado del producto y lo compara con su última entrada. Solo registra si cambió, o si no tiene entradas, como en el alta.
- **Dónde se llama,** siempre dentro de la transacción del guardado:
  - al guardar el empaquetado, después de propagar al fraccionado;
  - en `propagar_al_fraccionado`;
  - al guardar el fraccionado.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; la migración nueva es la única. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1257 pasan, 0 fallan, 7 omitidas** (fase verde 38). |
| Base de desarrollo | Antes, un respaldo: `respaldos/gamagestion_antes_historial_20261025.dump`. Después se aplicó la migración y se ejecutaron `poblar_inventario --limpiar` y `poblar_descuentos`: 68 productos, cada uno con la entrada de su alta. |
| Verificación manual | A cargo del autor. Desde el admin, revisar el historial después de modificar un producto, su umbral o la fórmula. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-537 a CP-550 quedan aprobados a partir de la fase verde 38.

## 7. Próximo paso

CU-120, la pantalla para ver el historial de un producto. Antes hay que decidir:

- desde dónde se abre;
- el orden y las columnas;
- el permiso;
- si se puede ver el historial de un producto dado de baja.
