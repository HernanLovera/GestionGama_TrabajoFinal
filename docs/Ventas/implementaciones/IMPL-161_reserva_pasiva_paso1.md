# IMPL-161: la reserva pasiva, paso 1 — lo reservado y el vencimiento de las reservas

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de ventas (y el correo de la cancelación, en clientes) |
| **Tipo de cambio** | Paso 1 del plan de la reserva pasiva (D-928): decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/11/2026): el cambio y sus reglas (respuestas 293 a 302 y 304 a 306), el plan (303), los casos (307 y 308), las pruebas (309), la función `items_reservados` (310) y la implementación con la corrección del resultado esperado de CP-1667 (311) |
| **Decisiones** | D-928 a D-935 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-312 deja de valer |
| **Pruebas** | CP-1660 a CP-1668, nuevos (sección 25) |
| **Documentación** | CU-80 (secuencia alternativa 4), CU-126 |

---

## 1. Qué se resolvió

- **Lo reservado.** Las unidades de una reserva pendiente quedan apartadas sin salir del stock. `ventas.servicios.unidades_reservadas(producto, ahora=None)` y `unidades_reservadas_por_lote(producto, ahora=None)` dicen cuántas, en total y por lote. Cuentan solo las reservas pendientes que no vencieron y que no tienen un cobro con Mercado Pago en curso (su stock ya lo apartó la orden).
- **La duración.** `Reserva.DURACION` = 48 horas; a las 48 horas justas la reserva venció.
- **La cancelación de las vencidas.** `ventas.servicios.cancelar_reservas_vencidas(ahora=None)` las deja "Anulada", con el anuncio "Cancelación automática de reserva" ("RVA-… (pasaron 48 horas)") y el correo al cliente. Bloquea cada reserva y la vuelve a leer, y no toca las que ya no están pendientes ni las que tienen un cobro en curso.
- **La tarea.** `apps.ventas.tasks.cancelar_reservas_vencidas`, cada hora en punto.
- **El correo.** `notificar_cancelacion_reserva` y `enviar_cancelacion_reserva` (clientes) suman `vencida=False`; con `vencida=True` el texto es "Tu reserva RVA-… fue cancelada porque pasaron 48 horas sin que se confirmara.".

Las operaciones que usan el stock (vender, cobrar con Mercado Pago, fraccionar, reservar desde el enlace y confirmar) todavía no usan lo reservado: son los pasos 2 a 5.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `Reserva.DURACION` y el docstring de la reserva. |
| `apps/ventas/servicios.py` | `items_reservados` (aprobada en la respuesta 310), `unidades_reservadas`, `unidades_reservadas_por_lote` y `cancelar_reservas_vencidas`. |
| `apps/ventas/tasks.py` | La tarea `cancelar_reservas_vencidas`. |
| `config/settings/base.py` | La programación `cancelar-reservas-vencidas` (cada hora en punto). |
| `apps/clientes/servicios.py`, `apps/clientes/tasks.py` | `vencida` en el pedido y en el envío del correo. |
| `apps/ventas/tests/test_cancelacion_automatica.py` | La sección 25 (CP-1660 a CP-1668). |
| `docs/Ventas/pruebas/PRUEBAS_ventas_modelos.md` | D-928 a D-935, la sección 25, D-312 marcada, las tablas y los cambios al TF. |

Sin migraciones.

## 3. Registros

- [Pruebas_FRoja_Ventas_40.md](../pruebas/Pruebas_FRoja_Ventas_40.md): las 10 pruebas nuevas fallan.
- [Pruebas_FVerde_Ventas_34.md](../pruebas/Pruebas_FVerde_Ventas_34.md): la suite completa, 3303 pasan, 0 fallan, 7 omitidas.
- [Pruebas_Mutacion_Ventas_35.md](../pruebas/Pruebas_Mutacion_Ventas_35.md): 17 de 17 mutantes detectados.
