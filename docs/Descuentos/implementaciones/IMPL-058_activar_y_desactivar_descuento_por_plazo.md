# IMPL-058: activar y desactivar un descuento por plazo (paso 6)

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos (vista y tabla de plazos); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20 y 21/10/2026): decisiones, pruebas e implementación (con un cambio propio en el mensaje) |
| **Decisiones** | D-201 a D-205 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-398 a CP-407 (21 casos) |
| **Documentación** | CU-98, CU-99, sus DSS, CO-111 y CO-112 y sus DSD; RNF-04, RNF-10; RF-20, RF-21; D-152, D-167 |

---

## 1. Qué se resolvió

El paso 6 del plan del módulo: activar y desactivar un descuento por plazo con los botones de la columna "Disponibilidad", sin confirmación, recargando la pantalla con el mensaje. Al activar, el mensaje informa desde cuándo se aplica (CU-98 paso 3).

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-201 a D-205): sin confirmación, como los CU (D-201); el mensaje al activar informa desde cuándo se aplica, y solo está habilitado el botón que cambia el estado (D-202); un solo permiso, `descuentos.act_desac_descuento`, sin el cual no aparece ninguno de los dos botones (D-203); cuando no se puede, la pantalla se recarga con el aviso y no se anuncia (D-204).

Al aprobar la implementación, el autor cambió el texto del mensaje cuando el plazo incluye la fecha actual por "Comenzará a aplicarse inmediatamente."; se ajustó lo esperado en CP-403 y CP-404 y la descripción de D-202 y de CP-403.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 10 CP con su documentación y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md) |
| Fase roja | En una copia con la vista vaciada: **18 de 21 casos fallan por su regla** (repetida con las pruebas ajustadas al texto del autor). | [Pruebas_FRoja_Descuentos_8.md](../pruebas/Pruebas_FRoja_Descuentos_8.md) |
| Implementación | Verificada en una copia; aprobada con el cambio de texto del autor. | — |
| Fase verde | **968 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Descuentos_7.md](../pruebas/Pruebas_FVerde_Descuentos_7.md) |
| Mutación | 19 mutaciones, 19 detectadas. | [Pruebas_Mutacion_Descuentos_7.md](../pruebas/Pruebas_Mutacion_Descuentos_7.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/views/plazo.py` | `cambiar_estado_plazo(request, pk, activar)` rehecha: permiso, descuento por plazo no dado de baja, `activar()` o `desactivar()` del modelo a través de `ejecutar_operacion`, mensaje (al activar, desde cuándo se aplica) o aviso, y siempre la recarga de la pantalla. |
| `_tabla_plazo.html` | Los botones "Activar" y "Desactivar" solo con el permiso (el botón que no corresponde ya se deshabilitaba). |
| `apps/usuarios/servicios.py` | Permiso `descuentos.act_desac_descuento` (gerente y empleado). |
| Pruebas | `apps/descuentos/tests/test_vistas_estado_plazo.py` (nuevo). |

Además, se corrigió un enlace en [Pruebas_FRoja_Descuentos_7.md](../pruebas/Pruebas_FRoja_Descuentos_7.md): su ejecución anterior es la fase verde 5, no la 6.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **968 pasan, 0 fallan, 9 omitidas** (fase verde 7). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-398 a CP-407, aprobados a partir de la fase verde 7.

## 7. Próximo paso

El paso 7 del plan: la baja de un descuento por plazo (CU-89).
