# Pruebas — Fase verde 12 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: registrar una venta en efectivo (paso 7) |
| **Pruebas** | Todas las del proyecto; detalle de CP-685 a CP-708 y CP-660 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_15.md](Pruebas_FRoja_Ventas_15.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-089, D-359 a D-365): el atributo `clave_cobro` de la venta y su uso en `Venta.registrar`, con la migración `0002_clave_cobro` (aplicada también en la base real, con respaldo previo); las vistas en `apps/ventas/views/registro.py`, sus direcciones y sus tres ventanas; el botón &quot;Registrar venta&quot; y los mensajes en la pantalla de ventas; el permiso `ventas.registrar_venta`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1765** |
| Pasaron (`.`) | **1759** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura de `apps/ventas/views/registro.py`: 93 % (ver la sección 3).

Al verificar la propuesta se corrigió la prueba de CP-699: buscaba la palabra `checked` para comprobar que la casilla no estuviera marcada, y esa palabra también aparece en el código que habilita el botón; ahora busca el atributo. No cambia lo que verifica el caso.

## 2. Casos

| Sección | CP | Ejecuciones | Resultado |
|---|---|---|---|
| 14. Clave de cobro (modelo) | CP-685 a CP-688 | 4 | PASARON |
| 7. Registrar una venta (pantalla) | CP-689 a CP-708 | 32 | PASARON |
| 2. Pestañas y barra superior (pantalla) | CP-660 (ajustado) | 3 | PASARON |

**Interpretación.** Los 36 casos nuevos pasan, y todos fallaban en la fase roja. Las 6 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto sigue pasando.

## 3. Líneas sin ejecutar en las vistas del registro

Ninguna prueba ejecuta estos caminos de `registro.py`, aunque el código los contempla:

- código vacío al agregar (Ingrese el código del producto.) y cantidad que no es un número (La cantidad debe ser un número.);
- lo cargado roto al quitar, confirmar, volver o cancelar (CP-697 lo prueba solo al agregar), y dos formas de lo cargado roto que no se probaron (un texto válido que no es una lista, como un número, y una cantidad que no es finita, como Infinity o NaN);
- la venta que cambió y ya no se puede armar;
- una falla inesperada al registrar (No se pudo registrar la venta. Intente nuevamente.).

Se consultan al autor junto con el resultado de la mutación.
