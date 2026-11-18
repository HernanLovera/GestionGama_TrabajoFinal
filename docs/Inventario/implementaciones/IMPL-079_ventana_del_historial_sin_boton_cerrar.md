# IMPL-079: ventana del historial sin el botón Cerrar

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario (plantilla) |
| **Tipo de cambio** | Prueba modificada, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (25/10/2026): pedido del cambio, prueba, documentación e implementación |
| **Decisiones** | D-290, ampliada (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-553, en `apps/inventario/tests/test_vistas_historial.py` |
| **Documentación** | CU-120 |

---

## 1. Qué se resolvió

El autor pidió que la ventana del historial de un producto (IMPL-078) no tenga el botón Cerrar: se cierra solo con la X de la esquina.

## 2. Decisión del autor

- **D-290 (ampliada):** la ventana se cierra solo con la X de la esquina; no tiene un botón Cerrar.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | A CP-553 se le agregó que la ventana no tenga el botón Cerrar, en la prueba y en su resultado esperado. Aprobado por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md), sección 21 |
| Fase roja | En una copia, con la plantilla como estaba: **falla CP-553**. | [Pruebas_FRoja_Inventario_39.md](../pruebas/Pruebas_FRoja_Inventario_39.md) |
| Implementación | Aprobada junto con la prueba. | — |
| Fase verde | **1265 pasan, 0 fallan, 7 omitidas**. | [Pruebas_FVerde_Inventario_40.md](../pruebas/Pruebas_FVerde_Inventario_40.md) |
| Mutación | 1 mutación (volver a poner el botón), detectada por CP-553. | [Pruebas_Mutacion_Inventario_22.md](../pruebas/Pruebas_Mutacion_Inventario_22.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/templates/inventario/partials/_modal_historial.html` | Se quitó el bloque con el botón Cerrar; el comentario de la cabecera dice que se cierra con la X. |
| Pruebas | `apps/inventario/tests/test_vistas_historial.py`: CP-553 verifica que no esté el botón Cerrar. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1265 pasan, 0 fallan, 7 omitidas** (fase verde 40). |
| Verificación manual | A cargo del autor: que la ventana se vea bien sin el botón y se cierre con la X. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-553 queda aprobado a partir de la fase verde 40.
