# IMPL-081: opciones controladas en la base, en inventario y descuentos

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de inventario y gestión de descuentos (modelos) |
| **Tipo de cambio** | Corrección: pruebas nuevas, fases rojas, implementación (fases verdes) y verificación por mutación de los dos módulos a la vez |
| **Aprobado por** | Autor del proyecto (27/10/2026): decisiones, pruebas, implementación y migración de la base real |
| **Decisiones** | D-328 (en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)) y D-329 (en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md)); antecedente: D-327 de ventas |
| **Pruebas** | CP-591 (inventario) y CP-592 (descuentos) |
| **Documentación** | Modelo relacional (enums `tipo_medicion`, `estado_stock`, `tipo_producto` y `estado_desc`) |

---

## 1. Qué se resolvió

**Las opciones solo se controlaban en la validación.** En la revisión de huecos del módulo de ventas se encontró que Django guarda los atributos con opciones (`choices`) como texto común, no como el enum del modelo relacional. Por eso la base aceptaba cualquier texto si se escribía directamente en ella: con una actualización masiva, un script o un error en el código.

El autor decidió corregirlo en ventas (D-327) y, después del paso 1 de ventas, también en inventario y descuentos. Usuarios queda para cuando se implemente ese módulo. Las dos correcciones se hicieron juntas, a pedido del autor.

## 2. Decisiones del autor

- **D-328 (inventario).** Cada atributo con opciones tiene una restricción en la base que admite solo sus opciones: `tipo_medicion`, `estado_stock` y `tipo_producto` del producto, y `tipo_producto` del historial.
- **D-329 (descuentos).** El estado del descuento (`estado_desc`) tiene una restricción en la base que admite solo "Activo" e "Inactivo".

## 3. Proceso

| Etapa | Inventario | Descuentos |
|---|---|---|
| Pruebas | CP-591 (sección 14), aprobado por el autor | CP-592 (sección 23, nueva), aprobado por el autor |
| Fase roja | 8 fallan (valores inválidos que la base acepta), 9 pasan (opciones válidas): [Pruebas_FRoja_Inventario_40.md](../../Inventario/pruebas/Pruebas_FRoja_Inventario_40.md) | 2 fallan, 2 pasan: [Pruebas_FRoja_Descuentos_22.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_22.md) |
| Implementación | Verificada en una copia y aprobada | Verificada en una copia y aprobada |
| Fase verde | **1558 pasan, 0 fallan, 7 omitidas**: [Pruebas_FVerde_Inventario_41.md](../../Inventario/pruebas/Pruebas_FVerde_Inventario_41.md) | La misma ejecución: [Pruebas_FVerde_Descuentos_21.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_21.md) |
| Mutación | 8 de 8 detectadas: [Pruebas_Mutacion_Inventario_23.md](../../Inventario/pruebas/Pruebas_Mutacion_Inventario_23.md) | 2 de 2 detectadas: [Pruebas_Mutacion_Descuentos_21.md](../../Descuentos/pruebas/Pruebas_Mutacion_Descuentos_21.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | En `Producto`, tres restricciones (`producto_tipo_medicion_valido`, `producto_estado_stock_valido` y `producto_tipo_producto_valido`), con su mensaje, como la del stock no negativo que ya existía. En `HistorialProducto`, la restricción `historialproducto_tipo_producto_valido`, que usa `Producto.TipoProducto.values`. Dentro de `Meta` no se ven las clases de opciones del propio modelo, por eso en `Producto` las opciones van escritas. |
| `apps/inventario/migrations/0007_opciones_en_la_base.py` | Nueva: crea las cuatro restricciones. |
| `apps/descuentos/models.py` | En `Descuento`, la restricción `descuento_estado_valido`, y la importación de `Q`. |
| `apps/descuentos/migrations/0004_estado_en_la_base.py` | Nueva: crea la restricción. |
| Pruebas | `apps/inventario/tests/test_models.py` (CP-591, en `TestIntegridad`) y `apps/descuentos/tests/test_models.py` (CP-592, clase nueva `TestOpcionesEnLaBase`). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1558 pasan, 0 fallan, 7 omitidas**. |
| Base real | <ul><li>Antes de migrar se comprobó, con una consulta de solo lectura, que todos los productos, las entradas del historial y los descuentos tenían valores dentro de las opciones.</li><li>Respaldo: `respaldos/gamagestion_antes_opciones_20261027.dump`.</li><li>`migrate` aplicó `descuentos.0004` e `inventario.0007`, y las cinco restricciones existen en la base.</li></ul> |
| Verificación manual | No aplica: no cambia ninguna pantalla. |
