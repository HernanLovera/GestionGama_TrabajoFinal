# IMPL-198: los logs de inventario y de descuentos

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría (paso 2b): las instancias de los logs de inventario y de descuentos |
| **Tipo de cambio** | Paso 2b del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11/2026): las respuestas 913 a 919; las pruebas en la copia y la ejecución solo de los módulos que se modifican (920); las pruebas y los nombres de las partes de las instancias (921); la implementación, sus nombres y la corrección del resultado esperado de CP-2068 (922); los controles agregados tras la mutación (923 a 928). |
| **Decisiones** | D-1145 a D-1151 ([PRUEBAS_auditoria_inventario_descuentos.md](../pruebas/PRUEBAS_auditoria_inventario_descuentos.md)) |
| **Pruebas** | CP-2058 a CP-2069 (`apps/inventario/tests/test_auditoria.py`); CP-2070 a CP-2079 (`apps/descuentos/tests/test_auditoria.py`); CP-463, CP-465 y CP-466 adaptadas (`apps/inventario/tests/test_vistas_lotes.py`) |

---

## 1. Qué se resolvió

- **Cada operación de inventario y de descuentos guarda su antes y su después** (la tabla de la sección 5 del documento de pruebas). Cada objeto se lee de la base, con sus renglones: los lotes del producto expirable y los productos del descuento por plazo.
- **Los objetos afectados** (el fraccionado de un paquete que se modifica y el descuento por expiración de un producto que se da de baja o al que se le vencen lotes) figuran en las dos instancias con su identificación y solo los datos que cambiaron. Si no cambió nada, no figuran. Si son dos descuentos, el segundo se llama &quot;descuento por expiración 2&quot;.
- **La fórmula de cálculo** guarda la fórmula antes y después y, en la posterior, la cantidad de productos recalculados (los paquetes activos con precio de compra y sus fraccionados activos), sin sus precios.
- **La carga y la modificación de lotes** se registran y se anuncian según cómo se abrió la ventana: &quot;Carga de lotes&quot; si la pidió el sistema, &quot;Modificación de lotes&quot; si la abrió el usuario.
- **El inicio y el fin de un descuento por expiración**, en la tarea de medianoche, dejan su log del sistema, junto con el cambio de estado: si el log falla, el descuento queda como estaba y la tarea sigue con los demás. El anuncio sale después de guardar.
- **El inicio y el fin de un descuento por plazo** ya no son operaciones de la lista: quedan 73.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/servicios.py` | `agregar_afectado`; `OPERACIONES` sin el inicio y el fin de los descuentos por plazo (73). |
| `apps/inventario/auditoria.py` | Nuevo: `datos_del_producto`, `del_producto`, `de_la_formula`, `productos_recalculados`. |
| `apps/descuentos/auditoria.py` | Nuevo: `del_descuento`. |
| `apps/inventario/views/clasificaciones.py`, `umbral.py`, `formula.py` | El antes y el después de cada operación. |
| `apps/inventario/views/productos.py` | El antes y el después del alta, la modificación, la baja y el fraccionamiento; las ayudas `fotos_de_la_modificacion`, `despues_de_la_modificacion`, `descuentos_por_expiracion`, `fotos_de_la_baja`, `despues_de_la_baja`. |
| `apps/inventario/views/lotes.py` | &quot;Carga de lotes&quot; o &quot;Modificación de lotes&quot;, con el antes y el después. |
| `apps/inventario/tasks.py` | El vencimiento de lotes con su descuento como afectado: `descuento_del_producto`, `antes_del_vencimiento`, `despues_del_vencimiento`. |
| `apps/descuentos/views/plazo.py`, `expiracion.py` | El antes y el después de las altas, las modificaciones, las bajas y la activación y desactivación. |
| `apps/descuentos/tasks.py` | `revisar_expiracion`: el cambio de estado y su log en una transacción; el anuncio, después. |
| Pruebas | Nuevas: `apps/inventario/tests/test_auditoria.py` (18 pruebas) y `apps/descuentos/tests/test_auditoria.py` (10). Adaptadas: CP-463, CP-465 y CP-466 (&quot;Modificación de lotes&quot;). |
| Documentos | Nuevo: [PRUEBAS_auditoria_inventario_descuentos.md](../pruebas/PRUEBAS_auditoria_inventario_descuentos.md), con D-1145 a D-1151 y CP-2058 a CP-2079. En [PRUEBAS_auditoria_modelos.md](../pruebas/PRUEBAS_auditoria_modelos.md), la lista de las operaciones sin el inicio y el fin de los descuentos por plazo; en `Extras/Cambios_pendientes_documentacion3.md`, una fila más en la sección 1.13. |

## 3. Problemas al implementar

- **La fórmula, en números enteros.** CP-2068 esperaba el IVA y la ganancia como texto con decimales; en el modelo son enteros y el log los guarda así. Se corrigió el resultado esperado en la prueba y en el documento, y se informó al autor antes de aprobar (respuesta 922).
- **El orden de la tarea.** La primera versión de la prueba de CP-2078 dependía del orden en que la tarea recorre los descuentos; se reescribió para que no dependa de él.
- **La mutación, sin lanzar.** Después de la fase verde, la mutación no se lanzó hasta que el autor preguntó por ella, y el autor esperó una hora en vano. Quedó como regla: la mutación se lanza en el mismo turno en que cierra la fase verde.

## 4. Registros

- [Pruebas_FRoja_Auditoria_3.md](../pruebas/Pruebas_FRoja_Auditoria_3.md): 29 fallan y 61 pasan, como se esperaba.
- [Pruebas_FVerde_Auditoria_3.md](../pruebas/Pruebas_FVerde_Auditoria_3.md): suite completa, 3967 pasan, 0 fallan y 1 omitida (CP-281, pendiente para después del módulo). Con los controles de la respuesta 928 (CP-2079 y las pruebas ampliadas de CP-2062, CP-2067 y CP-2068), pasan las 91 pruebas de auditoría de inventario y de descuentos y las de lotes.
- [Pruebas_Mutacion_Auditoria_3.md](../pruebas/Pruebas_Mutacion_Auditoria_3.md): 39 de 42 detectados y 3 equivalentes.

## 5. Pendiente

- **Pasos 2c a 2f:** ventas y clientes; usuarios y roles; proveedores y pedidos; informes y auditoría. Al cerrar el paso 2, una prueba que controle que cada una de las 73 operaciones tenga su log verificado.
