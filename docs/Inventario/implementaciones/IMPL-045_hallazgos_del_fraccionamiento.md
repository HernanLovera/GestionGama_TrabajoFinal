# IMPL-045: hallazgos de la verificación por mutación del fraccionamiento

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas) |
| **Tipo de cambio** | Pruebas ampliadas, ajuste de la implementación, fase roja (en una copia), fase verde y verificación por mutación |
| **Aprobado por** | Autor del proyecto (18/10/2026): agregar los casos, quitar el singular "1 unidad" y aceptar las mutaciones equivalentes |
| **Pruebas** | CP-253 y CP-257 (un caso nuevo cada uno) |
| **Documentación** | CU-25 pasos 2 y 4; D-78, D-135, D-136, D-138 |

---

## 1. Qué se resolvió

La [verificación por mutación 14](../pruebas/Pruebas_Mutacion_Inventario_14.md) del fraccionamiento (IMPL-044) dejó cinco mutaciones sin detectar. El autor decidió:

| Mutación | Decisión |
|---|---|
| M22 (coma decimal) | Agregar un caso: CP-253 suma un paquete por peso de 12,5 kg ("Contenido de cada paquete: 12,5 kg"). |
| M31 (singular en la confirmación) | Agregar un caso: CP-257 suma la confirmación de 1 paquete. |
| M42 ("1 unidad" en el detalle) | Quitar ese singular de la implementación: no tiene sentido fraccionar un paquete de una sola unidad. El detalle dice siempre "unidades" (D-136 actualizada). |
| M38 y M49 | Aceptarlas como equivalentes: la cantidad se controla en el formulario y en el modelo al confirmar, y cualquiera de los dos muestra el error. |

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | Aprobadas por el autor; el documento actualiza CP-253, CP-257 y D-136. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En una copia, con las dos reglas rotas (M22 y M31): **los dos casos nuevos fallan**; los que ya existían siguen pasando. | [Pruebas_FRoja_Inventario_32.md](../pruebas/Pruebas_FRoja_Inventario_32.md) |
| Fase verde | **671 pasan, 0 fallan, 14 omitidas.** | [Pruebas_FVerde_Inventario_33.md](../pruebas/Pruebas_FVerde_Inventario_33.md) |
| Mutación | M22 y M31 ahora se detectan; M42 ya no aplica; M38 y M49, equivalentes aceptadas. | [Pruebas_Mutacion_Inventario_15.md](../pruebas/Pruebas_Mutacion_Inventario_15.md) |

## 3. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/views/productos.py` | `aplicar_fraccionar`: el detalle dice siempre "unidades". |
| `apps/inventario/tests/test_vistas_fraccionar.py` | CP-253 con el caso `peso_con_decimales`; CP-257 parametrizado con 2 y 1 paquetes. |

## 4. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 33: 257 aprobados y 11 pendientes (las integraciones con módulos todavía no implementados o adaptados, entre ellas CP-268).

## 5. Próximo paso

Paso 8: baja de productos (CU-03 y CU-06).
