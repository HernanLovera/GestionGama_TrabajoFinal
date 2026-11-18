# IMPL-037: el código identificador solo admite letras mayúsculas y dígitos

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (modelo) |
| **Tipo de cambio** | Ajuste de pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/10/2026): decisión, pruebas e implementación |
| **Decisiones** | D-104 (en [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md)) |
| **Pruebas** | CP-39 y CP-58 (ajustados): 4 casos nuevos |
| **Documentación** | CU-01 paso 6 y excepción 6 |

---

## 1. Qué se resolvió

Al planificar el alta de productos en la pantalla (paso 3), el autor decidió que el usuario puede escribir el código en minúsculas, pero que el formulario lo convierta a mayúsculas. También decidió que **el modelo rechace** un código con minúsculas o con caracteres que no sean letras o dígitos (D-104). El modelo aceptaba minúsculas: "a1" era un caso válido de CP-39.

Como es una regla del modelo, se hizo con su propio ciclo TDD antes del alta en la pantalla, que se apoya en ella.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | CP-39 acepta "A1" y rechaza "a1", "tor001" y "Tor001"; CP-58 rechaza "clv001f". Documento: D-104 y el cambio pendiente en CU-01 (sección 8). Aprobado por el autor. | [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md) |
| Fase roja | **Los 4 casos nuevos fallan** (`DID NOT RAISE`): el modelo los aceptaba. | [Pruebas_FRoja_Inventario_24.md](../pruebas/Pruebas_FRoja_Inventario_24.md) |
| Fase verde | **466 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_25.md](../pruebas/Pruebas_FVerde_Inventario_25.md) |
| Mutación | 3 mutaciones, las 3 detectadas; los 4 casos nuevos fallan con la de su regla (acepta minúsculas). | [Pruebas_Mutacion_Inventario_7.md](../pruebas/Pruebas_Mutacion_Inventario_7.md) |

## 3. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `validar_codigo` admite solo `A-Z` y `0-9` (antes `A-Za-z0-9`). El mensaje dice "El código solo puede tener letras mayúsculas y números, sin espacios." Vale para el código del producto y para el del fraccionado. |
| `apps/inventario/tests/test_models.py` | CP-39 y CP-58 ajustados. |

## 4. Pendientes que el autor dejó para más adelante

- Los productos ya cargados en la base de desarrollo con códigos en minúsculas no pasarían la validación al volver a guardarse. Se corrigen más adelante.
- El comando `poblar_inventario` arma códigos con guion, que ya eran inválidos por D-21. Se corrige en el paso 10.

## 5. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 25. Resultado: 171 aprobados y 9 pendientes (integraciones con módulos todavía no implementados).

## 6. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **466 pasan, 0 fallan, 12 omitidas** (fase verde 25). |

## 7. Próximo paso

El alta de productos en la pantalla (paso 3). Antes, el autor va a hacer algunas preguntas.
