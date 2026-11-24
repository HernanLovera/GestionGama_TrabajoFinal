# Pruebas — Mutación 6 — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | El admin de las notificaciones (D-1276). El recorrido de CU-118 no tiene código propio: recorre el panel, ya verificado en la mutación 2. |
| **Pruebas** | Para cada mutante: `apps/notificaciones/tests/test_admin.py` (CP-2244) |
| **Ejecución anterior** | [Pruebas_Mutacion_Notificaciones_5.md](Pruebas_Mutacion_Notificaciones_5.md) |
| **Implementación** | [IMPL-215](../implementaciones/IMPL-215_admin_y_recorrido_de_las_notificaciones.md) |
| **Método** | 10 mutantes en una copia del proyecto igual a él, sobre `apps/notificaciones/admin.py`. Cada uno cambia una regla, se corre la prueba del admin y se restaura el archivo. La base de prueba se crea de nuevo en cada corrida. Sin mutantes, no falla ninguna. |

---

## 1. Primera corrida: 6 de 10 detectados

Sobrevivieron cuatro, y el autor decidió (respuestas 1170 a 1172):

| Mutante | Qué cambia | Decisión |
|---|---|---|
| A02 | las copias, sin la regla de solo consulta | **Equivalente:** si la notificación no se puede modificar, Django muestra sus copias también de solo lectura. Se deja la regla en las copias, como en el admin de auditoría (1170). |
| A04 | sin el filtro de si salió bien | CP-2244 verifica que los filtros estén en el costado de la lista (el admin acepta filtrar por cualquier campo desde la dirección) (1171). |
| A05 | sin el filtro de la operación | Ídem. |
| A10 | el detalle, sin el canal de las copias | CP-2244 verifica la columna &quot;Canal&quot; y el valor de cada copia (el nombre de cada copia, que Django muestra, ya incluía el canal) (1172). |

## 2. Con los cambios de la prueba: 9 de 9 detectables, y A02 equivalente

| Mutante | Qué cambia | Resultado |
|---|---|---|
| A01 | la notificación se puede modificar | Detectado (CP-2244) |
| A02 | las copias, sin la regla de solo consulta | Equivalente (ver arriba) |
| A03 | sin las copias en la notificación | Detectado (CP-2244) |
| A04 | sin el filtro de si salió bien | Detectado (CP-2244) |
| A05 | sin el filtro de la operación | Detectado (CP-2244) |
| A06 | busca en la operación en lugar del mensaje | Detectado (CP-2244) |
| A07 | de la más antigua a la más reciente | Detectado (CP-2244) |
| A08 | la lista sin quién la causó | Detectado (CP-2244) |
| A09 | las copias con una lista propia | Detectado (CP-2244) |
| A10 | el detalle, sin el canal de las copias | Detectado (CP-2244) |

A04, A05 y A10 se corrieron de nuevo con la prueba cambiada; los demás no dependen de ese cambio.

## 3. Sobrevivientes

Ninguno, salvo el mutante equivalente A02.
