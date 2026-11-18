# IMPL-076: herramientas del módulo de descuentos (paso 15)

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos (tarea diaria, admin y datos de ejemplo); inventario (datos de ejemplo); configuración (tareas programadas) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/10/2026): decisiones, pruebas, implementación y refuerzo de CP-532 |
| **Decisiones** | D-275 a D-281 (en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)) |
| **Pruebas** | CP-520 a CP-536, en `test_tareas.py`, `test_admin.py` y `test_comandos.py` |
| **Documentación** | RNF-04, RNF-05, RNF-07, RNF-10; D-70, D-141, D-150, D-155, D-162, D-167, D-235, D-269 |

---

## 1. Qué se resolvió

Es el último paso del plan del módulo. Las cuatro herramientas eran anteriores a la metodología con pruebas:

- **Tarea diaria:** estaba rota. Llamaba a un método que ya no existe y no actualizaba los estados.
- **Admin:** estaba vacío.
- **`poblar_descuentos`:** estaba roto. Usaba los nombres anteriores de los campos y solo cargaba plazos.
- **`poblar_inventario`:** funcionaba, pero no marcaba ningún producto como expirable.

## 2. Decisiones del autor

- **D-275.** Las notificaciones dentro del sistema, para el personal, y el correo a los clientes (RNF-07) son cosas distintas. El correo queda para el módulo de clientes, que podrá usar los anuncios de inicio de un descuento.
- **D-276.** La tarea `revisar_descuentos` corre todos los días a las 00:00, cuando cambia el día. Para cada descuento por expiración no dado de baja, quita los lotes vencidos (descontando el stock) y recalcula el estado. Si uno falla, sigue con los demás.
- **D-277.** Los anuncios de la tarea salen sin usuario ("Operación del Sistema") y solo cuando algo cambia:
  - el vencimiento de lotes;
  - el inicio y el fin de un descuento por expiración;
  - el inicio y el fin de la vigencia de un plazo.
- **D-278.** Si las unidades vencidas dejan al producto bajo el umbral, se inicia la reposición automática.
- **D-279.** El admin funciona como el de inventario: solo se modifican el nombre y el porcentaje, no se agrega ni se borra nada, la baja usa la operación del modelo y los lotes solo se consultan.
- **D-280. `poblar_inventario`:**
  - marca como expirables las pinturas, el diluyente, el cemento y la cal;
  - deja 3 productos dados de baja, marcados directamente en la base;
  - con `--limpiar` borra también los descuentos.
- **D-281. `poblar_descuentos`:**
  - carga plazos y descuentos por expiración, con los casos necesarios para revisar las pantallas;
  - no duplica si se ejecuta de nuevo;
  - con `--limpiar` vuelve a cargar lo mismo.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 17 CP nuevos con su documentación. Aprobados por el autor. | [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md), secciones 20 a 22 |
| Fase roja | En una copia con la tarea nueva vacía: **19 de 24 casos fallan por su regla**. Pasan los 5 casos de "no ocurre". | [Pruebas_FRoja_Descuentos_21.md](../pruebas/Pruebas_FRoja_Descuentos_21.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1238 pasan, 0 fallan, 7 omitidas**. Se repitió después del refuerzo de CP-532. | [Pruebas_FVerde_Descuentos_20.md](../pruebas/Pruebas_FVerde_Descuentos_20.md) |
| Mutación | 26 mutaciones, 26 detectadas. En la primera corrida M18 sobrevivió y CP-532 se reforzó, con aprobación del autor. | [Pruebas_Mutacion_Descuentos_20.md](../pruebas/Pruebas_Mutacion_Descuentos_20.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/tasks.py` | Reescrito. `revisar_descuentos(fecha=None)` hace la tarea; `revisar_expiracion` procesa un descuento por expiración; `anunciar` anuncia sin usuario los inicios y fines. Se eliminó la tarea anterior `limpiar_lotes_vencidos`. |
| `config/settings/base.py` | La tarea programada es `revisar_descuentos`, a las 00:00. |
| `apps/descuentos/admin.py` | El admin de los descuentos por plazo y por expiración, con la acción "Dar de baja", y el de los lotes, solo para consultar. |
| `apps/descuentos/management/commands/poblar_descuentos.py` | Reescrito con las operaciones del modelo (`crear` y `asociar_lotes`). |
| `apps/inventario/management/commands/poblar_inventario.py` | Las seis líneas expirables, `_dar_de_baja_algunos` y el borrado de los descuentos en `--limpiar`. |
| Pruebas | Nuevos: `test_tareas.py`, `test_admin.py` y `test_comandos.py`. |

Las ayudas nuevas (`revisar_expiracion`, `anunciar` y `_dar_de_baja_algunos`) las aprobó el autor.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1238 pasan, 0 fallan, 7 omitidas** (fase verde 20). |
| Verificación manual | A cargo del autor, en la base de desarrollo y con un respaldo previo (`pg_dump`): `poblar_inventario --limpiar` y `poblar_descuentos`, y revisar las pantallas (descuentos activos e inactivos, el aviso de unidades sin cargar y el producto tachado en un plazo). Revisar también el admin. La tarea se puede ejecutar a mano con `revisar_descuentos()` desde `manage.py shell`. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-520 a CP-536 quedan aprobados a partir de la fase verde 20. **Con este paso se completa el plan del módulo de descuentos.**

## 7. Pendientes que quedan fuera del módulo

- **Clientes:** el correo a los clientes cuando un descuento entra en vigencia (RNF-07, D-275).
- **Notificaciones:**
  - avisar a todos los usuarios cuando queden unidades sin cargar en lotes (D-254);
  - mostrar los anuncios sin usuario como "Operación del Sistema" (D-277).
- **Ventas:** el historial de descuentos (CU-100), que el plan dejó para ese módulo.
- **Pedidos:** la carga de lotes al confirmar la llegada de un pedido (DEP-07b, CP-112).
- **Inicio de sesión:** volver a la pantalla donde estaba el usuario (D-247).
