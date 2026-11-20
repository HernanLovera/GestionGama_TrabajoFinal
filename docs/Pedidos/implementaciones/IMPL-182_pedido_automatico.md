# IMPL-182: el pedido automático (reposición, paso 10b)

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (el pedido automático) y proveedores (el cierre de la consulta automática) |
| **Tipo de cambio** | Paso 10b del plan (orden del 20/11): decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 668 a 673, 676 a 679, los documentos, las pruebas y la implementación |
| **Decisiones** | D-1040 a D-1042 ([PRUEBAS_pedidos_modelos.md](../pruebas/PRUEBAS_pedidos_modelos.md)) |
| **Pruebas** | CP-1948 a CP-1950 (`apps/pedidos/tests/test_models.py`, sección 9); CP-1951 a CP-1953 (`apps/proveedores/tests/test_models.py`, sección 26); CP-1954, el recorrido de CU-102 (`apps/pedidos/tests/test_vistas_pedido_automatico.py`) |
| **Documentación** | CU-102, CU-34 (secuencias alternativas 1b y 2), RF-22, RF-23 |

---

## 1. Qué se resolvió

- **La reposición automática termina en un pedido**: cuando una consulta automática se cierra con ofertas (al responder el último proveedor o al vencer), el cierre pide en segundo plano la tarea `realizar_pedido_automatico`, que le pide a la mejor oferta lo que ofreció, al precio que respondió. El pedido queda automático (sin usuario), vinculado a la consulta, que queda Finalizada; el correo es el del pedido desde una consulta (con los códigos del catálogo del proveedor). Se anuncia a todos &quot;Pedido de reposición automática&quot;.
- **Si el correo falla**, no queda el pedido, la consulta sigue Respondida (se puede pedir a mano desde el análisis) y se anuncia la falla. Si un usuario ya pidió a mano, la tarea no hace nada.
- **Sin ofertas**, la consulta automática queda Finalizada y se anuncia a todos que la reposición no se concretó.
- **Una consulta manual** no cambia: queda Respondida hasta que el usuario decida.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/models.py` | `realizar_desde_consulta`: sin usuario, el pedido es automático. |
| `apps/pedidos/tasks.py` | Nuevo: la tarea `realizar_pedido_automatico`. |
| `apps/proveedores/models.py` | `Consulta.cerrar`: la automática con ofertas pide la tarea; sin ofertas, el aviso. |
| Pruebas | La sección 9 de `apps/pedidos/tests/test_models.py`, la 26 de `apps/proveedores/tests/test_models.py` y el nuevo `test_vistas_pedido_automatico.py`. |
| Documentos | D-1040 a D-1042, CP-1948 a CP-1954, el recorrido CP-1954 en `Casos_recorrido_por_CU.md` y los cambios al TF (CU-102 y CU-34) en `Cambios_pendientes_documentacion3.md`. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_9.md](../pruebas/Pruebas_FRoja_Pedidos_9.md): 6 fallan, 175 pasan.
- [Pruebas_FVerde_Pedidos_9.md](../pruebas/Pruebas_FVerde_Pedidos_9.md): la suite completa, 3800 pasan, ninguna falla, 1 omitida (CP-281).
- [Pruebas_Mutacion_Pedidos_9.md](../pruebas/Pruebas_Mutacion_Pedidos_9.md): 11 de 12 detectados (C04 sin caso, respuesta 679).

## 4. Problemas y cambios durante el trabajo

- **La respuesta 673** se había anotado como decidida sin que el autor la respondiera; se volvió a plantear (opción a, sin caso de prueba, porque el lapso es de menos de un segundo con celery funcionando).
- **El nombre del producto del aviso sin ofertas** se toma de la primera respuesta (todos los proveedores reciben los mismos productos), como la ventana de la consulta, en lugar de una consulta propia de PostgreSQL.

## 5. En el servidor

Reiniciar celery: hay una tarea nueva (`apps.pedidos.tasks.realizar_pedido_automatico`). Sin migración.

## 6. Pendiente

- Probar en el navegador una reposición completa: bajar el umbral de un producto, que los proveedores respondan por sus enlaces y ver el pedido automático en la pantalla de pedidos.
- El siguiente paso del plan: corregir las pruebas que simulan pedidos.
