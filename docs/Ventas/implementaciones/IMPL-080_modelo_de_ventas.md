# IMPL-080: modelo de ventas y reservas, y app de clientes (paso 1)

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de ventas (modelo); clientes (app nueva, solo la tabla); configuración (apps activadas) |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (26/10/2026 y 27/10/2026): decisiones, pruebas e implementación |
| **Decisiones** | D-293 a D-327 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)) |
| **Pruebas** | CP-558 a CP-590 |
| **Documentación** | CU-76, CU-77, CU-79, CU-80, CU-81, CU-100; CO-84 a CO-88; RF-12, RF-13; RNF-09; modelo relacional (Venta, ItemVenta, Reserva, ItemReserva, HistorialDescuento, Cliente) |

---

## 1. Qué se resolvió

**El modelo del módulo de ventas, hecho de nuevo desde la documentación.** El modelo anterior (anterior a la metodología con pruebas, con una migración que nunca se aplicó) se reemplazó por las cinco tablas del modelo relacional con los cambios que decidió el autor en el paso 0 (D-293 a D-313).

**La app de clientes, solo con su tabla** (D-314), para que la venta (cliente opcional) y la reserva (cliente obligatorio) apunten a ella desde el principio. Sus operaciones y pantallas quedan para el módulo de clientes.

**La revisión de huecos del paso 1** (pedido del autor del 27/10/2026) agregó:

- las pruebas que faltaban: las reglas comunes con los dos items y cada valor también en la base;
- las reglas que relacionan los importes y el formato de los códigos (D-322 a D-326);
- el control de las opciones en la base (D-327). Este último es un hueco que también tienen inventario y descuentos, y se corrige en ellos después del paso 1.

## 2. Decisiones del autor

Todas registradas en la sección 2 de [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md):

- **D-293 a D-313:** paso 0.
- **D-314 a D-321:** paso 1:
  - app de clientes;
  - código siguiente con `pg_advisory_xact_lock`;
  - item sin descuento con 0;
  - valores válidos;
  - decimales de la cantidad;
  - razón y notas según el estado;
  - borrados.
- **D-322 a D-327:** revisión de huecos:
  - los importes del item cuadran;
  - descuento y porcentaje;
  - total de la venta;
  - ganancia y pérdida;
  - formato de los códigos;
  - opciones en la base.

Además, el autor pidió:

- dos clases completas para los items (`ItemVenta` e `ItemReserva`), sin una clase abstracta común;
- llamarlos "item" en lugar de "renglón" en el modelo, en las pruebas y en su documento;
- después de la verificación por mutación 1, dos casos nuevos de los borrados (CP-589 y CP-590) y quitar de la restricción de razón y notas la condición de razón no vacía, que ya controla la restricción de las opciones.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 33 CP con su documentación. Aprobados por el autor. | [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md) |
| Fase roja 1 | En el proyecto: no se pueden cargar las pruebas (no existe `apps.clientes`). | [Pruebas_FRoja_Ventas_1.md](../pruebas/Pruebas_FRoja_Ventas_1.md) |
| Fase roja 2 | En una copia con el esqueleto del modelo (CP-558 a CP-581): **94 fallan por su regla**, 20 pasan. | [Pruebas_FRoja_Ventas_2.md](../pruebas/Pruebas_FRoja_Ventas_2.md) |
| Fase roja 3 | En la misma copia, después de la revisión de huecos (CP-558 a CP-588): **195 fallan por su regla**, 74 pasan. | [Pruebas_FRoja_Ventas_3.md](../pruebas/Pruebas_FRoja_Ventas_3.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1534 pasan, 0 fallan, 7 omitidas** (269 de ventas). | [Pruebas_FVerde_Ventas_1.md](../pruebas/Pruebas_FVerde_Ventas_1.md) |
| Mutación 1 | 86 mutaciones, 82 detectadas. Sobreviven M06, por una condición redundante, y M25, M56 y M78, por tres borrados que no verificaba ningún caso. | [Pruebas_Mutacion_Ventas_1.md](../pruebas/Pruebas_Mutacion_Ventas_1.md) |
| Fase roja 4 | Con CP-589 y CP-590 y "item" en lugar de "renglón" (CP-558 a CP-590): **198 fallan por su regla**, 74 pasan. | [Pruebas_FRoja_Ventas_4.md](../pruebas/Pruebas_FRoja_Ventas_4.md) |
| Fase verde 2 | Sin la condición redundante: **1537 pasan, 0 fallan, 7 omitidas** (272 de ventas). | [Pruebas_FVerde_Ventas_2.md](../pruebas/Pruebas_FVerde_Ventas_2.md) |
| Mutación 2 | 86 mutaciones, **86 detectadas**, cada una por un caso de su regla. | [Pruebas_Mutacion_Ventas_2.md](../pruebas/Pruebas_Mutacion_Ventas_2.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `config/settings/base.py` | Se activan `apps.ventas` y `apps.clientes`. La URL de ventas sigue comentada hasta tener pantallas. |
| `apps/clientes/` (nueva) | `Cliente` con las columnas del modelo relacional (`dni_cliente` y `telefono_cliente` únicos, `baja`) y su migración inicial. |
| `apps/ventas/models.py` | Reemplazado. Contiene: <ul><li>`siguiente_codigo`;</li><li>`Reserva`, `Venta`, `ItemReserva`, `ItemVenta` y `HistorialDescuento`, cada uno con sus reglas en la validación (`clean` y validadores, con el error en el dato que corresponde) y en la base (restricciones);</li><li>la función `importe` y las constantes `NO_NEGATIVO` y `CANTIDAD_POSITIVA`, aprobadas por el autor.</li></ul> |
| `apps/ventas/migrations/0001_initial.py` | Reemplazada por la nueva, generada del modelo. **Aplicada en la base real** el 27/10/2026, con permiso del autor, junto con la de clientes, después del respaldo `respaldos/gamagestion_antes_ventas_20261027.dump`. Antes se comprobó que la base no tenía tablas ni migraciones registradas de ventas ni de clientes. |
| Pruebas | `apps/ventas/tests/__init__.py`, `conftest.py` y `test_models.py` (CP-558 a CP-590). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1537 pasan, 0 fallan, 7 omitidas** (fase verde 2). |
| Base real | `migrate` aplicó `clientes.0001` y `ventas.0001`; quedaron las 6 tablas con sus 30 restricciones. |
| Verificación manual | No aplica: el paso no tiene pantallas. |

## 6. Pendiente

- Después del paso 1: las restricciones de las opciones en inventario y descuentos (D-327), como corrección aparte.
