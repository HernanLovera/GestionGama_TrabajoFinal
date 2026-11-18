# IMPL-057: modificación de descuento por plazo (paso 5)

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos (formulario, vistas y plantillas); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/10/2026): decisiones, pruebas, implementación y mutación equivalente |
| **Decisiones** | D-196 a D-200 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-386 a CP-397 (32 casos) |
| **Documentación** | CU-88, su DSS, CO-98 y CO-99 y sus DSD; RNF-04, RNF-10; RF-20, RF-21; D-149, D-153, D-167 |

---

## 1. Qué se resolvió

El paso 5 del plan del módulo: la modificación del nombre y el porcentaje de un descuento por plazo desde la pantalla de descuentos. Las fechas y los productos no se modifican y se muestran como información.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-196 a D-200): el flujo como el de la modificación de producto (D-196); el formulario con el nombre y el porcentaje, y las fechas y la cantidad de productos como información (D-197); el permiso `descuentos.modificar_descuento_plazo` (D-198); un descuento inexistente, dado de baja o por expiración informa que no existe, y uno inactivo se modifica sin cambiar su estado (D-199).

En la implementación el autor además decidió: que el formulario de la modificación sea independiente del del alta (sin herencia entre ellos); aprobó la función `plazo_a_modificar`, con el mismo patrón que `producto_a_modificar` del inventario; y aceptó como equivalente la mutación M18 (los errores del modelo al guardar, un camino que no se alcanza), como M22 del paso 4.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 12 CP con su documentación y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md) |
| Fase roja | En una copia con las vistas de la modificación vaciadas: **31 de 32 casos fallan por su regla**. | [Pruebas_FRoja_Descuentos_7.md](../pruebas/Pruebas_FRoja_Descuentos_7.md) |
| Implementación | Verificada en una copia y aprobada con los formularios separados. | — |
| Fase verde | **947 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Descuentos_6.md](../pruebas/Pruebas_FVerde_Descuentos_6.md) |
| Mutación | 18 mutaciones, 17 detectadas; M18, equivalente por decisión del autor. | [Pruebas_Mutacion_Descuentos_6.md](../pruebas/Pruebas_Mutacion_Descuentos_6.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/forms.py` | `DescPorPlazoModificarForm` (nombre y porcentaje, con `agregar_errores()`), que reemplaza al formulario anterior de la modificación. El formulario del alta no cambia. |
| `apps/descuentos/views/plazo.py` | `plazo_a_modificar` (permiso y descuento por plazo no dado de baja, con la cantidad de productos) y las vistas `editar_plazo`, `confirmar_editar_plazo`, `volver_editar_plazo` y `aplicar_editar_plazo` rehechas; la modificación se guarda con `DescPorPlazo.modificar()` a través de `ejecutar_operacion`. |
| `_modal_editar_plazo.html` | Los dos campos, la información de fechas y cantidad de productos, "Guardar"; sin permiso o sin descuento, solo el aviso. |
| `_tabla_plazo.html` | El botón de modificar solo con el permiso. |
| `apps/usuarios/servicios.py` | Permiso `descuentos.modificar_descuento_plazo` (gerente y empleado). |
| Pruebas | `apps/descuentos/tests/test_vistas_modificar_plazo.py` (nuevo). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **947 pasan, 0 fallan, 9 omitidas** (fase verde 6). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-386 a CP-397, aprobados a partir de la fase verde 6.

## 7. Próximo paso

El paso 6 del plan: activar y desactivar un descuento por plazo (CU-98 y CU-99).
