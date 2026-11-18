# IMPL-065: pedido de la carga de lotes y vencimiento de los lotes (paso 11a)

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos (modelo, DEP-07b) e inventario (modelo: aumento de stock) |
| **Tipo de cambio** | Corrección de un punto de contacto y de una regla del modelo: pruebas reescritas y nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/10/2026): decisiones, pruebas e implementación |
| **Decisiones** | D-234 y D-235 (en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md); D-234 también en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)); modifican D-77, D-158, D-162 y D-180 |
| **Pruebas** | Descuentos: CP-315, CP-316, CP-328 y CP-448 (nuevo). Inventario: CP-103 a CP-105, CP-126 y CP-112 (omitida hasta implementar pedidos) |
| **Documentación** | CU-91, CU-103, RNF-05, RNF-07; DEP-07b en [Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md) |

---

## 1. Qué se resolvió

Es la primera parte del paso 11 (carga y modificación de lotes), que el autor aprobó dividir en tres:

- **11a:** el pedido de la carga y la regla de vencimiento. Es este registro.
- **11b:** ver y modificar los lotes.
- **11c:** las aperturas automáticas de la ventana de carga.

**DEP-07b** tenía el mismo problema que DEP-07a (IMPL-061). El modelo de inventario lo llamaba en `save()` al aumentar el stock de un expirable, como si una función del modelo pudiera abrir la ventana de carga. Además lanzaba `NotImplementedError`, y por D-77 una falla deshacía el aumento.

**Regla de vencimiento.** El autor cambió cuándo vence un lote: puede vencer hoy, y se elimina recién al día siguiente.

## 2. Decisiones del autor

- **D-234.** El modelo ya no avisa a descuentos cuando aumenta el stock: el aumento se completa y las unidades nuevas quedan por cargar. La carga la pide la pantalla que provocó el aumento, con `solicitar_carga_de_lotes(usuario, producto)`, que devuelve la dirección de la ventana o `None`. Hay tres casos de carga automática:
  - al confirmar la llegada de un pedido (con varios productos, las ventanas en cadena);
  - al crear el descuento de un producto con stock;
  - al fraccionar, si el fraccionado tiene descuento.

  Solo la disminución se sigue revisando al guardar.
- **D-235.** Un lote puede vencer hoy. Vence al terminar el día de su fecha y se elimina, con sus unidades, al día siguiente. Un lote con fecha anterior no cuenta para aplicar el descuento ni para su estado, aunque la tarea diaria todavía no lo haya eliminado.

En la misma conversación, el autor fijó también las decisiones de 11b y 11c (ver la memoria del plan): la ventana de carga, la visualización de lotes con "Modificar lotes", el ícono de advertencia y la propuesta al fraccionar con "Aceptar" y "Cargar a mano". Se registran como decisiones en esos pasos.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | Casos reescritos y CP-448 nuevo, con su documentación y dos filas de cambios al TF (CU-91 paso 4 y RNF-05). Aprobados por el autor. | [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md), [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) |
| Fase roja | En una copia, sin cambiar el código: **6 casos fallan por su regla**. Los 13 restantes verifican lo que no cambia; CP-112 está omitida. | [Pruebas_FRoja_Descuentos_13.md](../pruebas/Pruebas_FRoja_Descuentos_13.md) |
| Implementación | Verificada en una copia (1059 pasan) y aprobada. | — |
| Fase verde | **1059 pasan, 0 fallan, 10 omitidas.** | [Pruebas_FVerde_Descuentos_12.md](../pruebas/Pruebas_FVerde_Descuentos_12.md) |
| Mutación | 10 mutaciones, 10 detectadas. | [Pruebas_Mutacion_Descuentos_12.md](../pruebas/Pruebas_Mutacion_Descuentos_12.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | En `save()` del empaquetado y del fraccionado, un aumento de stock ya no llama a `solicitar_carga_de_lotes`; solo la disminución descuenta de los lotes. Se quitó la importación. |
| `apps/descuentos/servicios.py` | DEP-07b: `solicitar_carga_de_lotes(usuario, producto)`, con el contrato nuevo. Sigue lanzando `NotImplementedError` hasta 11c, cuando exista la ventana de carga. |
| `apps/descuentos/models.py` | Ver el detalle debajo de la tabla. |
| Pruebas | `apps/inventario/tests/test_models.py`: CP-103 usa un descuento real, porque el modelo ya no llama a DEP-07b; se quitó su simulador. `apps/descuentos/tests/test_models.py`: CP-315, CP-316, CP-328, CP-448 y el orden de una importación que ruff marcaba. `apps/descuentos/tests/conftest.py`: sin el simulador de DEP-07b. |
| Documentación | D-234 y D-235; D-77, D-158, D-162 y D-180 con su aclaración; DEP-07b y la tabla de pruebas en el documento de dependencias. |

Los cambios en `apps/descuentos/models.py` son tres, más una limpieza:

- `Lote.validar` acepta un lote que vence hoy y rechaza uno de fecha anterior ("La fecha de vencimiento no puede ser anterior a hoy.").
- `quitar_lotes_vencidos` elimina los lotes con fecha anterior a la consultada.
- `aplica_en` ya no cuenta un lote de fecha anterior.
- Se quitó la importación de `timedelta`, que quedó sin uso.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `makemigrations --check` | Sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1059 pasan, 0 fallan, 10 omitidas** (fase verde 12). Hay 2 casos menos que en la fase verde 11: CP-315 pierde el caso de hoy, CP-126 pierde los dos de aumento y se suma CP-448. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-103 a CP-105, CP-126, CP-315, CP-316, CP-328 y CP-448 quedan aprobados a partir de la fase verde 12. CP-112 queda pendiente hasta implementar pedidos.

## 7. Próximo paso

11b: ver y modificar los lotes. Incluye el botón "Ver (N)" de la pestaña por expiración, con el ícono de advertencia si faltan unidades por cargar, y la ventana con "Modificar lotes" (CU-97 y CU-91 en modo manual), con el permiso `descuentos.cargar_lotes`.
