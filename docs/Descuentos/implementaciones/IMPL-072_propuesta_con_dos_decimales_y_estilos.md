# IMPL-072: la propuesta de lotes con dos decimales y los estilos de las ventanas (corrección del paso 11c-2)

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos (modelo: la propuesta de lotes; estilos de las ventanas de los lotes) |
| **Tipo de cambio** | Corrección: pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/10/2026): diagnóstico, pruebas e implementación |
| **Decisiones** | D-260 (en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)) y D-261 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-493, en `apps/descuentos/tests/test_servicios.py`, y CP-494, en `apps/inventario/tests/test_vistas_fraccionar.py` |
| **Documentación** | CU-25, CU-91, DEP-07c; D-72, D-157, D-258, D-259 |

---

## 1. Qué se resolvió

El autor encontró dos problemas al probar el paso 11c-2 a mano.

**1. La propuesta de lotes no se podía guardar.** El paquete tenía dos lotes, de 5 y de 30 paquetes, y se fraccionaron 6. Al aceptar la propuesta, la carga mostraba "Asegúrese de que no haya más de 2 decimales". Agregar o quitar lotes no lo resolvía, y hubo que recargar la página y cargar los lotes a mano.

- **Causa.** El lote de 5 paquetes se descontó entero, así que su cantidad venía de la base con dos decimales (`5.00`). El contenido del paquete también viene con dos (`100.00`). Su producto conserva cuatro decimales (`500.0000`). El valor era correcto, pero el lote admite dos decimales y no se podía guardar. Como ese lote seguía en la lista, el error se repetía con cualquier cambio.
- **Por qué no lo detectó CP-268.** En esa prueba el lote del paquete era más grande que lo fraccionado. En ese caso, lo que se descuenta sale del número de paquetes pedido, que no viene de la base, y no aparecían decimales de más.

**2. La ventana de carga se veía mal sobre el inventario.** El botón "-" no tenía su diseño y el calendario aparecía cortado.

- **Causa.** Esos estilos estaban en `descuentos.css`, una hoja que solo carga la pantalla de descuentos.

El fraccionamiento y el descuento de los lotes del paquete funcionaban bien.

## 2. Decisiones del autor

- **D-260.** Cada cantidad de la propuesta se deja con dos decimales, como los lotes (D-157).
- **D-261.** Los estilos que usan las ventanas de los lotes pasan a `modales.css`, que se carga en todo el sistema.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | **CP-493** (unitaria): el paquete se lee de la base y un lote se descuenta entero. **CP-494** (integración, el caso exacto del autor): lotes de 5 y 35 paquetes, se fraccionan 6 y se acepta la propuesta, tanto si carga todo como si hay que completar unidades. Aprobadas por el autor. | [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md) y [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En una copia sin cambios en el código: **fallan los 3 casos**, como en la prueba del autor. | [Pruebas_FRoja_Descuentos_18.md](../pruebas/Pruebas_FRoja_Descuentos_18.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1152 pasan, 0 fallan, 7 omitidas**. | [Pruebas_FVerde_Descuentos_17.md](../pruebas/Pruebas_FVerde_Descuentos_17.md) |
| Mutación | 2 mutaciones (sin redondear y redondeando a cuatro decimales), 2 detectadas. | [Pruebas_Mutacion_Descuentos_17.md](../pruebas/Pruebas_Mutacion_Descuentos_17.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/models.py` | `calcular_propuesta_lotes` redondea cada cantidad a dos decimales (`quantize(Decimal("0.01"))`). El valor no cambia. |
| `static/css/descuentos.css` | Se quitan `.btn-tabla` (con su hover y su estado deshabilitado) y las dos reglas del calendario de la fecha del lote. |
| `static/css/modales.css` | Nueva sección "Ventanas de los lotes de un descuento" con esos estilos, sin cambios. |
| Pruebas | CP-493 y CP-494. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1152 pasan, 0 fallan, 7 omitidas** (fase verde 17). |
| Verificación manual | A cargo del autor. Repetir el caso: lotes de 5 y 30, fraccionar 6 y aceptar. Abierta sobre el inventario, la ventana de carga tiene que verse igual que en la pantalla de descuentos (el botón "-" y el calendario). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-493 y CP-494 quedan aprobados a partir de la fase verde 17.

## 7. Próximo paso

Pasos 12 a 15 del plan del módulo.
