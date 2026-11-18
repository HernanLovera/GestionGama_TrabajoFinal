# IMPL-125: El DNI y el teléfono demasiado largos

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de clientes |
| **Tipo de cambio** | Corrección (el mismo defecto que D-675 corrigió en usuarios): decisión, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: D-678, la corrección en el modelo (`clean_fields`, repetida en `Cliente` en lugar de compartida con `Usuario`), CP-1279 y CP-1280 y la implementación |
| **Decisiones** | D-678 (en [PRUEBAS_clientes_modelos.md](../pruebas/PRUEBAS_clientes_modelos.md), referida en [PRUEBAS_clientes_pantallas.md](../pruebas/PRUEBAS_clientes_pantallas.md)) |
| **Pruebas** | CP-1279 (modelo) y CP-1280 (pantalla del alta), nuevos |
| **Documentación** | Ninguna del TF: cumple lo que ya decía D-427 |

---

## 1. Qué se resolvió

- **Un DNI o un teléfono más largos que el tope de la base informan solo el mensaje del formato.** Antes, un DNI de 16 dígitos o un teléfono de 21 sumaban el mensaje genérico de Django ("Asegúrese de que este valor tenga como máximo 15 caracteres (tiene 16)."), aunque D-427 dice que su largo lo limita el formato.
- Vale para el alta y la modificación del modelo y, por lo tanto, para los formularios del alta y de la modificación, que usan el control del modelo.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja 15 | Fallan las 6 ejecuciones (los dos mensajes). | [Pruebas_FRoja_Clientes_15.md](../pruebas/Pruebas_FRoja_Clientes_15.md) |
| Fase verde 13 | **2684 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Clientes_13.md](../pruebas/Pruebas_FVerde_Clientes_13.md) |
| Mutación 12 | **6 de 6.** | [Pruebas_Mutacion_Clientes_12.md](../pruebas/Pruebas_Mutacion_Clientes_12.md) |

## 3. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/clientes/models.py` | `Cliente.clean_fields`: en el DNI y el teléfono, si el formato falla, no se informa además el tope de la columna (como `Usuario.clean_fields`). |

Sin cambios en la base de datos, en los formularios ni en las plantillas.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| Pautas de seguridad del autor | No cambia qué se acepta: solo qué mensaje se informa. Sin violaciones. |
| `pytest` | Ver la sección 2. |
| Verificación manual | A cargo del autor: en el alta de un cliente, escribir un DNI de 16 dígitos y un teléfono de 21, y ver un solo mensaje en cada uno. |

## 5. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_clientes_d678` (el modelo, las dos pruebas y los dos documentos de pruebas).
- **El mismo código en dos modelos:** `Usuario` y `Cliente` tienen su propio `clean_fields`; si se agrega otro modelo con DNI o teléfono, conviene repetirlo.
