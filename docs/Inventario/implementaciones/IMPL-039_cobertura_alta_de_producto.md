# IMPL-039: cobertura de los hallazgos de la mutación 8 (alta de producto)

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas) |
| **Tipo de cambio** | Pruebas ampliadas, fase roja (en una copia), fase verde y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/10/2026): agregar los casos, pruebas y documento |
| **Pruebas** | CP-184 (un paso nuevo) y CP-192 (seis datos nuevos): 7 casos |
| **Documentación** | CU-01 paso 6 y excepciones; D-57, D-59, D-105 |

---

## 1. Qué se resolvió

La [verificación por mutación 8](../pruebas/Pruebas_Mutacion_Inventario_8.md) del alta de producto (IMPL-038) mostró siete reglas implementadas que ningún caso verificaba: que "Cancelar" controle el permiso de alta (M12) y seis reglas del formulario (M44 a M49). El autor pidió agregarlas.

No hicieron falta casos nuevos: se ampliaron dos que ya verificaban esas reglas.

| CP | Cambio | Cubre |
|---|---|---|
| CP-184 | Un cuarto paso: enviar "Cancelar" sin el permiso de alta; se informa que no tiene acceso. | M12 |
| CP-192 | Seis datos inválidos más, cada uno con su error en el campo y sin pedir la confirmación: código del fraccionado igual al del paquete; código de fraccionado en un producto no fraccionable; contenido 2,5 midiendo por unidades; precio de compra que lleva el de venta por encima del máximo; reposición 0; stock -1. | M44 a M49 |

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | Aprobadas por el autor; el documento actualiza CP-184 y CP-192 (que suma D-57 y D-59 a sus referencias). | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En una copia, con las siete reglas rotas a la vez: **los 7 casos nuevos fallan**. | [Pruebas_FRoja_Inventario_26.md](../pruebas/Pruebas_FRoja_Inventario_26.md) |
| Fase verde | Sin cambios en la implementación (las reglas ya estaban): **505 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_27.md](../pruebas/Pruebas_FVerde_Inventario_27.md) |
| Mutación | Las siete mutaciones antes no detectadas ahora se detectan, cada una por el caso de su regla. Con la verificación 8, las 51 mutaciones del paso 3 quedan detectadas. | [Pruebas_Mutacion_Inventario_9.md](../pruebas/Pruebas_Mutacion_Inventario_9.md) |

## 3. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/tests/test_vistas_alta_producto.py` | CP-184 y CP-192 ampliados. |

## 4. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 27: 188 aprobados y 9 pendientes (integraciones con módulos todavía no implementados).

## 5. Próximo paso

Paso 4: modificar productos, con el acuerdo del autor.
