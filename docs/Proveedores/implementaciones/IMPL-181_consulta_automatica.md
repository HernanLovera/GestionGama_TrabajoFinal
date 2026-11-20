# IMPL-181: la consulta automática (reposición, paso 10a)

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de proveedores (la consulta de disponibilidad automática) e inventario (el tope de la cantidad de reposición) |
| **Tipo de cambio** | Paso 10a del plan (orden del 20/11): decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 610 a 617, 668 a 675, los documentos, las pruebas, la implementación y la migración |
| **Decisiones** | D-1036 a D-1039 ([PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)); cambian D-699 (inventario) y completan D-780 y D-895 |
| **Pruebas** | CP-1942 a CP-1947 (`apps/proveedores/tests/test_models.py`, sección 25; CP-1947 es el recorrido de CU-35); en inventario, CP-85, CP-110, CP-1308, CP-232, CP-1304 y CP-1305 |
| **Documentación** | CU-35, CU-25 (secuencia alternativa 6), CU-26 (secuencia alternativa 6), RF-03, DEP-05 |

---

## 1. Qué se resolvió

- **La reposición automática ya funciona**: cuando el stock de un empaquetado queda por debajo de su umbral (al vender o fraccionar) o se responde &quot;Sí&quot; en la ventana del umbral, inventario llama `iniciar_reposicion_automatica`, que ahora registra la consulta automática.
- **`Consulta.consulta_automatica(producto)`**: con el producto bloqueado, no hace nada si está en un pedido pendiente (manual o automático) o en una consulta automática Pendiente o Respondida; consulta a los proveedores activos que lo tienen vinculado en su catálogo (con cualquier precio), por su cantidad de reposición; los correos salen en segundo plano y se anuncia &quot;Reposición automática&quot; a todos. Sin proveedores, no registra nada y lo anuncia como falla a todos.
- **El correo** de la automática dice &quot;Gama necesita reponer el siguiente producto:&quot; en lugar del mensaje.
- **La cantidad de reposición** tiene un tope de 100.000 (lo que acepta una consulta), en el modelo, en la base y en los formularios.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/proveedores/models.py` | `Consulta.consulta_automatica`. |
| `apps/proveedores/tasks.py` | El correo de la consulta automática. |
| `apps/proveedores/servicios.py` | `iniciar_reposicion_automatica` llama a la consulta automática; el comentario del archivo, al día. |
| `apps/inventario/models.py`, `apps/inventario/forms.py` | El tope de 100.000 de la cantidad de reposición, con la regla de la base `empaquetado_cant_reposicion_maxima`. |
| `apps/inventario/migrations/0011_tope_de_la_cantidad_de_reposicion.py` | Nueva (aplicada; respaldo `gamagestion_antes_tope_reposicion_20261120.dump`). |
| Pruebas | La sección 25 de `apps/proveedores/tests/test_models.py`; en inventario, CP-110 y CP-232 sin omitir y los topes. |
| Documentos | D-1036 a D-1039, CP-1942 a CP-1947, los casos de inventario, el recorrido CP-1947 en `Casos_recorrido_por_CU.md` y los cambios al TF en `Cambios_pendientes_documentacion3.md` (1.7). |

## 3. Registros

- [Pruebas_FRoja_Proveedores_28.md](../pruebas/Pruebas_FRoja_Proveedores_28.md): 17 fallan, 585 pasan.
- [Pruebas_FVerde_Proveedores_22.md](../pruebas/Pruebas_FVerde_Proveedores_22.md): la suite completa, 3793 pasan, ninguna falla, 1 omitida (CP-281).
- [Pruebas_Mutacion_Proveedores_21.md](../pruebas/Pruebas_Mutacion_Proveedores_21.md): 18 de 19 detectados (P13 equivalente, respuesta 675 a).

## 4. Problemas y cambios durante el trabajo

- **La cantidad de reposición** llegaba hasta 2.147.483.647 y una consulta acepta hasta 100.000: se fijó el tope en 100.000 en este paso (respuesta 613).
- **Un ayudante de las pruebas** pasaba dos veces el usuario del pedido (el caso del pedido automático de CP-1943); se corrigió antes de mostrar las pruebas.

## 5. En el servidor

Aplicar la migración `inventario/0011_tope_de_la_cantidad_de_reposicion` y reiniciar celery (la tarea de los correos de la consulta cambió).

## 6. Pendiente

- Probar en el navegador: bajar el umbral de un producto con proveedores que lo tengan en su catálogo y responder &quot;Sí&quot;; ver la consulta automática y los correos.
- El paso 10b: el pedido automático (CU-102), con las respuestas 668 a 673.
