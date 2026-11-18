# IMPL-059: baja de descuento por plazo (paso 7)

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos (vistas, URL y tabla de plazos); inventario y plantillas comunes (ventana de aviso); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/10/2026): decisiones, pruebas e implementación (con sus cambios: la ventana de aviso común y los nombres de las vistas) |
| **Decisiones** | D-206 a D-210 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-408 a CP-415 (16 casos) |
| **Documentación** | CU-89, su DSS, CO-100 y CO-101 y sus DSD; RNF-04, RNF-10; RF-20, RF-21; D-150, D-163, D-167 |

---

## 1. Qué se resolvió

El paso 7 del plan del módulo: la baja de un descuento por plazo desde la pantalla de descuentos, con confirmación. La baja es lógica (D-150) y se permite aunque el descuento haya participado en ventas (D-163).

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-206 a D-210): el flujo como la baja de producto, con el aviso de a cuántos productos dejará de aplicarse y sin mencionar el historial (D-206); "dar de baja" en lugar de "eliminar" en los textos (D-207; el autor corrige también el TF); el permiso `descuentos.baja_descuento_plazo` (D-208); un descuento inexistente, ya dado de baja o por expiración informa que no existe, y uno activo o inactivo se puede dar de baja (D-209).

En la implementación el autor además decidió: aprobar `plazo_a_dar_de_baja`, con el patrón de `plazo_a_modificar`; mover la ventana de aviso, que ya usaba la baja de productos, a las plantillas comunes del proyecto (`templates/partials/_modal_aviso.html`), porque la usan los dos módulos; y llamar a las vistas y sus URL `baja_plazo` y `aplicar_baja_plazo` (antes `eliminar_plazo` y `aplicar_eliminar_plazo`, D-210).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 8 CP con su documentación y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md) |
| Fase roja | En una copia con las vistas vaciadas: **15 de 16 casos fallan por su regla** (repetida con los nombres nuevos de las URL). | [Pruebas_FRoja_Descuentos_9.md](../pruebas/Pruebas_FRoja_Descuentos_9.md) |
| Implementación | Verificada en una copia; aprobada con los cambios del autor. | — |
| Fase verde | **984 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Descuentos_8.md](../pruebas/Pruebas_FVerde_Descuentos_8.md) |
| Mutación | 16 mutaciones, 16 detectadas. | [Pruebas_Mutacion_Descuentos_8.md](../pruebas/Pruebas_Mutacion_Descuentos_8.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/views/plazo.py` | `plazo_a_dar_de_baja` (permiso y descuento por plazo no dado de baja, con la cantidad de productos), `baja_plazo` (la confirmación) y `aplicar_baja_plazo` (`dar_baja()` del modelo a través de `ejecutar_operacion`, mensaje y recarga), que reemplazan a `eliminar_plazo` y `aplicar_eliminar_plazo`. Se quitan la función `_obtener_plazo` y la importación de `_volver_al_listado`, que quedaron sin uso. |
| `apps/descuentos/urls.py` | URL `baja_plazo` (`plazo/<id>/baja/`) y `aplicar_baja_plazo` (`plazo/<id>/baja/aplicar/`). |
| `_tabla_plazo.html` | El botón de baja solo con el permiso; su texto para lectores de pantalla, "Dar de baja X". |
| `templates/partials/_modal_aviso.html` | La ventana de aviso, movida desde `apps/inventario/templates/inventario/partials/` (sin cambios en su contenido); la usan la baja de productos (`apps/inventario/views/productos.py`) y la de descuentos. |
| `apps/usuarios/servicios.py` | Permiso `descuentos.baja_descuento_plazo` (gerente y empleado). |
| Pruebas | `apps/descuentos/tests/test_vistas_baja_plazo.py` (nuevo). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **984 pasan, 0 fallan, 9 omitidas** (fase verde 8), incluidas las pruebas de la baja de productos del inventario, que usan la ventana de aviso movida. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-408 a CP-415, aprobados a partir de la fase verde 8.

## 7. Próximo paso

El paso 8 del plan: la consulta de un descuento por plazo (CU-96), con los productos dados de baja tachados en su lista (D-169).
