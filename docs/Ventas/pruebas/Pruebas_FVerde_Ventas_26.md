# Pruebas — Fase verde 26 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: la cancelación automática de las reservas y el correo de la cancelación (paso 10b) |
| **Pruebas** | Todas las del proyecto; detalle de CP-948 a CP-960 y de CP-788 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_35.md](Pruebas_FRoja_Ventas_35.md) |
| **Corrida conjunta** | [Pruebas_FVerde_Descuentos_29.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_29.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (08/11/2026), verificada antes en una copia (suite completa, `check`, `makemigrations --check` y hooks de pre-commit) y aplicada con respaldo de los archivos reemplazados: la revisión `cancelar_reservas_obsoletas` y el punto de contacto `descuento_en_reserva_pendiente` (ventas), con sus funciones `lotes_apartados` y `descuento_obsoleto`; sus llamadas desde la carga de lotes, la modificación de una expiración, quitar lotes vencidos, fraccionar, la venta (al descontar los lotes del producto), aprobar una orden de Mercado Pago y la tarea diaria; el correo de la cancelación (`notificar_cancelacion_reserva` y la tarea `enviar_cancelacion_reserva`, en clientes), también en la cancelación a mano; y en descuentos, `controlar_baja`, el rechazo de la baja y de la desactivación, y su pantalla. Sin cambios en la base. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2278** |
| Pasaron (`.`) | **2272** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-948 a CP-960 | 17 | PASARON |
| CP-788 (ajustado) | 1 | PASÓ |

## 3. Ajustes de las pruebas

- **CP-788 (paso 9b), aprobado por el autor:** su paso 1 desactivaba el descuento "Primavera", aplicado en una reserva pendiente, que la regla nueva (D-502) ya no permite (la suite completa de la copia lo mostró). Ahora le cambia el porcentaje al 30 %: sigue verificando que la reserva se muestre tal como se reservó. Con el código anterior también pasa.
- **CP-950,** después de su fase roja: fija la fecha en el 10/11/2026, porque la venta revisa las reservas con la fecha del día. Sin eso, la prueba dependería del día en que se corre. Lo que verifica no cambia.
