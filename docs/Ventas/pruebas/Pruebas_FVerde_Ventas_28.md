# Pruebas — Fase verde 28 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con efectivo (paso 10c) |
| **Pruebas** | Todas las del proyecto; detalle de CP-965 a CP-980, CP-797, CP-803 y CP-781 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_37.md](Pruebas_FRoja_Ventas_37.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (08/11/2026), verificada antes en una copia (suite completa, `check`, `makemigrations --check` y hooks de pre-commit) y aplicada con respaldo de los archivos reemplazados: en `Reserva`, `controlar_estado`, `controlar_stock`, `controlar_confirmacion` y `confirmar`; `Venta.guardar_venta` recibe el cliente y la reserva; `DescPorExpiracion.descontar_del_lote`; el formulario `ConfirmarReservaForm`; las cuatro vistas y direcciones de la confirmación y la ventana `_modal_confirmar_reserva.html`; el permiso `ventas.gestionar_reservas` en lugar de `ventas.cancelar_reserva`, y el botón Confirmar de la lista. Sin cambios en la base. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2297** |
| Pasaron (`.`) | **2291** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Hooks de pre-commit, `check` y `makemigrations --check`: sin problemas. Cobertura: `apps/ventas/forms.py` 100 %; `apps/ventas/views/reservas.py` 99 % (sin cubrir, la línea 235: el rechazo del modelo al registrar; ver la mutación 28).

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-965 a CP-972 | 9 | PASARON |
| CP-973 a CP-980 | 8 | PASARON |
| CP-797 y CP-803 (con el permiso de gestionar las reservas) | 2 | PASARON |
| CP-781 (ajustado) | 1 | PASÓ |

## 3. Ajustes de las pruebas

- **CP-781 (paso 10a), aprobado por el autor:** su prueba verificaba que el botón Confirmar no hiciera nada; ahora verifica que pida la ventana de la confirmación (D-510). La suite completa de la copia lo mostró.
- **CP-980, paso 3 nuevo, aprobado por el autor:** Confirmar cobro con el método "Mercado Pago" armado a mano vuelve con el error "Seleccione un método de pago." y no registra nada.
- **Las pruebas de las pantallas, al implementar:** la sesión dura 2 horas y, con la fecha fijada después de iniciarla, vencía. Ahora la fecha se fija antes de iniciar la sesión y, en CP-977, la sesión se vuelve a iniciar después de cada salto de fecha. Lo que verifican no cambia.
