# Pruebas — Fase roja 31 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de descuentos: las pruebas de caja blanca (D-914) y un descuento o un producto dado de baja mientras tanto (D-915) |
| **Pruebas** | `test_models.py` (CP-1636, CP-1637, CP-1638), `test_tareas.py` (CP-1639), `test_vistas_alta_plazo.py` (CP-1640), `test_vistas_modificar_plazo.py` (CP-1641, CP-1648), `test_vistas_modificar_expiracion.py` (CP-1642, CP-1649), `test_vistas_estado_plazo.py` (CP-1643), `test_vistas_alta_manual_expiracion.py` (CP-1644), `test_vistas_alta_expiracion.py` (CP-1645) y `test_reservas_pendientes.py` (CP-1646, CP-1647), en `apps/descuentos/tests/` |
| **Documentos de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-914, D-915, sección 32 y sección 6, el análisis) y [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 25) |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_30.md](Pruebas_FRoja_Descuentos_30.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (respuestas 232 a 234, 16/11/2026). |

---

## 1. Ejecución

En el proyecto, solo los casos nuevos: **18 pruebas, 11 fallan y 7 pasan.**

| Prueba | Por qué falla |
|---|---|
| CP-1636, modificar, activar y desactivar | No se rechaza: el plazo dado de baja mientras tanto se modifica, se activa o se desactiva. |
| CP-1637 | No se rechaza: el descuento por expiración dado de baja mientras tanto se modifica. |
| CP-1638, plazo y expiración | La baja guarda el nombre y el porcentaje viejos (&quot;Verano&quot;, 20; &quot;Vencimiento latex&quot;, 25) en lugar de lo que el otro usuario modificó (&quot;Nuevo nombre&quot;, 30). |
| CP-1640 | El alta se registra con un producto dado de baja mientras tanto y la pantalla se recarga. |
| CP-1641, CP-1642 | La modificación se hace y la pantalla se recarga. |
| CP-1643, activar y desactivar | La pantalla se recarga sin el mensaje &quot;El descuento está dado de baja.&quot;. |

**Las que pasan:** CP-1639, CP-1644, CP-1645, CP-1646, CP-1647, CP-1648 y CP-1649. Recorren caminos que el sistema ya resuelve y que ninguna prueba recorría. Se verificó que detectan una falla: con un cambio chico en el código que rompe el camino de cada una, las siete fallan.

| Caso | Cambio en el código | Resultado |
|---|---|---|
| CP-1639 | La tarea diaria sin el control de la falla al revisar las reservas | Falla |
| CP-1644 | El formulario del alta manual no pone los errores del modelo | Falla |
| CP-1645 | El formulario del alta automática no pone los errores del modelo | Falla |
| CP-1646 | La baja de un plazo no trata el rechazo por reserva pendiente | Falla |
| CP-1647 | Al pedir la baja de un descuento por expiración no se controlan las reservas pendientes | Falla |
| CP-1648, CP-1649 | &quot;Confirmar&quot; sin el control del formulario | Fallan |
