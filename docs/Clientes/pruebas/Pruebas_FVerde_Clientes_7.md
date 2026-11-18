# Pruebas — Fase verde 7 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la notificación de las promociones (paso 4 del plan) |
| **Pruebas** | Todas las del proyecto; detalle de CP-896 a CP-907, CP-870 y CP-885 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_7.md](Pruebas_FRoja_Clientes_7.md) |
| **Corrida conjunta** | [Pruebas_FVerde_Descuentos_28.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_28.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026): el modelo `EnlaceReserva` y su migración `0003_enlace_reserva` (aplicada también en la base real con la autorización del autor, después de respaldarla en `respaldos/gamagestion_antes_enlace_reserva_20261107.dump`, 37 tablas con datos); el punto de contacto `notificar_promocion` (`apps/clientes/servicios.py`); la tarea `enviar_promocion` y sus funciones auxiliares (`apps/clientes/tasks.py`); los textos nuevos de los correos de registro y de baja; y, en descuentos, los pedidos de la notificación. Antes de esta fase, el autor agregó la configuración de las pruebas (`config/settings/pruebas.py`: las tareas de Celery se ejecutan en el momento y nunca llegan al Redis real) y la eligió en `pytest.ini`. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2197** |
| Pasaron (`.`) | **2191** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes, los hooks de pre-commit pasan (black reacomodó la migración y la tarea, y se partió una línea larga que marcó ruff) y la suite completa pasa (2191). Con la configuración nueva de las pruebas, la suite anterior seguía pasando entera (salvo las dos pruebas de la fase roja de los textos de los correos). El código nuevo queda cubierto (`servicios.py` y `tasks.py` al 100 %); en `models.py` de clientes, la línea sin ejecutar es el `__str__` de `EnlaceReserva`.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-896 a CP-907 | 14 | PASARON |
| CP-870 y CP-885 (los textos nuevos de los correos) | 2 | PASARON |

**Interpretación.** Pasan las pruebas que fallaban en la fase roja. Antes eran 2171; se suman las 14 de la notificación y las 6 de descuentos (ver la corrida conjunta). Las 6 omitidas son las mismas de las ejecuciones anteriores.
