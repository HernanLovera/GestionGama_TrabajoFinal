# IMPL-160: La caja blanca de descuentos y un descuento o un producto dado de baja mientras tanto

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de descuentos |
| **Tipo de cambio** | Pruebas de caja blanca (plan de pruebas del TF) y la corrección de los defectos que encontraron, con TDD |
| **Aprobado por** | Autor del proyecto (16/11/2026): las respuestas 228 a 235 (las ocho operaciones, el rechazo, los casos, el alta por plazo, los documentos, las pruebas y la corrección) |
| **Decisiones** | D-914 (las pruebas de caja blanca) y D-915 (el rechazo), en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md); el análisis, en su sección 6 |
| **Pruebas** | CP-1636 a CP-1639 (modelo y tarea); CP-1640 a CP-1649 (pantallas) |
| **Registros** | [Fase roja 31](../pruebas/Pruebas_FRoja_Descuentos_31.md), [fase verde 30](../pruebas/Pruebas_FVerde_Descuentos_30.md), [mutación 29](../pruebas/Pruebas_Mutacion_Descuentos_29.md). Antes: [limpieza 1](../pruebas/Pruebas_Limpieza_Descuentos_1.md) (D-912, D-913) |

---

## 1. Qué se hizo

- **Análisis de caja blanca** de las ocho operaciones más complejas: el alta por plazo, activar y desactivar, la modificación, el alta por expiración, la baja, el reparto de las unidades, la tarea diaria y lo que hace descuentos en la carga de lotes. Para cada una se listaron sus decisiones y sus caminos independientes, y se verificó con la cobertura de cada prueba qué caso recorre cada camino.
  - **El reparto y la carga de lotes:** todos sus caminos ya estaban recorridos.
  - **Las otras seis:** se escribieron 14 casos para los caminos sin recorrer, con el resultado esperado de la documentación.
- **Los defectos.**
  - **Qué pasaba:** modificar, activar y desactivar guardaban el descuento leído antes. Si otro usuario lo daba de baja en el medio, la operación se hacía y el descuento volvía a quedar **activo**. La baja, al revés, pisaba lo que otro había modificado. Y el alta por plazo controlaba la baja de los productos leídos antes: un producto dado de baja en el medio quedaba en el descuento.
  - **Cómo quedó:** se rechazan con &quot;El descuento está dado de baja.&quot; (o, en el alta, con el error en los productos), sin cambiar nada. La baja guarda los datos actuales.
  - **En las pantallas:** al llegar ese rechazo a la modificación, los formularios fallaban (error interno), porque solo sabían poner errores de un campo. Ahora el error general va arriba del formulario, como ya decía su descripción.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/descuentos/models.py` | `Descuento.dar_baja`, `DescPorPlazo.modificar`, `activar`, `desactivar` y `DescPorExpiracion.modificar`: en una transacción, vuelven a leer el descuento bloqueado (`refresh_from_db` con `select_for_update`) antes de controlar y guardar. `DescPorPlazo.crear`: vuelve a leer los productos bloqueados, en orden de pk, y recién ahí controla la baja. Se importa `Producto`. Los docstrings explican por qué se vuelve a leer. |
| `apps/descuentos/forms.py` | `agregar_errores` de `DescPorPlazoModificarForm` y `DescPorExpiracionForm`: recorre `error.update_error_dict({})` en lugar de `error.message_dict`, que solo admite errores de un campo; los generales quedan arriba del formulario. |
| `apps/descuentos/tests/test_models.py` | Sección 32: CP-1636, CP-1637 y CP-1638. |
| `apps/descuentos/tests/test_tareas.py` | Sección 32: CP-1639. |
| `apps/descuentos/tests/test_vistas_*.py` y `test_reservas_pendientes.py` | Sección 25: CP-1640 a CP-1649. |
| Documentos | D-914, D-915, los 14 casos, la sección 6 (el análisis) y la trazabilidad de los dos documentos de pruebas. |

No hay migración: no cambia ningún campo.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 31 | Fallan 11 (el defecto: CP-1636, 1637, 1638, 1640, 1641, 1642, 1643); pasan CP-1639 y CP-1644 a CP-1649, que detectan su mutante. |
| Fase verde 30: descuentos, ventas, inventario, comun y los de clientes que usan descuentos | **2318 pasan, 0 fallan, 5 omitidas.** |
| Mutación 29 | 9 de 10 detectados; el bloqueo sin la lectura (M10) no se puede detectar en un solo hilo. |
| Pre-commit | Sin problemas. |

## 4. Pendiente

- Nada. Después de esta implementación (respuestas 236 a 238, 16/11/2026):
  - El rechazo de D-915 se anotó en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.9), como cambios a CU-87, CU-88, CU-89, CU-92, CU-98 y CU-99.
  - La tabla &quot;Elemento de la documentación → casos&quot; de los dos documentos se rearmó con las referencias de cada caso: ningún caso queda afuera (CP-1309 y CP-1310 incluidos). En modelos, las filas que habían quedado después de un separador volvieron a la tabla y se unieron las de RNF-04 y RNF-05, que estaban repetidas. Las decisiones que la tabla nombraba y el caso no se agregaron a las referencias del caso.
