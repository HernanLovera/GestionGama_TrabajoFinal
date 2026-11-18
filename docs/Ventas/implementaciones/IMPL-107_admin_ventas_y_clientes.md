# IMPL-107: el admin de ventas y de clientes

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de ventas y gestión de clientes (el panel de administración) |
| **Tipo de cambio** | Paso 11 del plan del módulo de ventas: decisiones, pruebas, fase roja, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (09/11/2026): el alcance (solo los admin, sin comandos de datos de ejemplo), el admin de ventas de solo lectura, el admin de clientes (con la baja sin correo y el cliente dado de baja de solo lectura), las pruebas, la implementación (opción a: sin una clase común de solo lectura) y los casos agregados por la mutación (opción a para CP-1019) |
| **Decisiones** | D-526, D-527 y D-529 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-528 (en [PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md)) |
| **Pruebas** | CP-1012 a CP-1014 (ventas) y CP-1015 a CP-1019 (clientes), nuevos |
| **Documentación** | CU-110, CU-111 (lo que el admin de clientes respeta) |

---

## 1. Qué se resolvió

- **El alcance del paso 11** quedó reducido a los admin, por decisión del autor:
  - los permisos de ventas y las tareas programadas ya estaban hechos en los pasos anteriores;
  - no hay comandos de datos de ejemplo de ventas, reservas ni clientes, porque son datos delicados y los de clientes mandarían correos reales.
- **El admin de ventas, todo de solo lectura:**
  - las ventas (con sus items), las reservas (con sus items), el historial de descuentos y las órdenes de pago;
  - con búsqueda por código y filtros (ventas por estado y método de pago; reservas y órdenes por estado);
  - no se agrega, modifica ni borra nada, y no hay acciones.
- **El admin de clientes:**
  - se modifican nombre, apellido, correo y teléfono, con `Cliente.modificar`;
  - el DNI y la baja son de solo lectura, y un cliente dado de baja solo se consulta;
  - no se agrega ni se borra;
  - la acción "Dar de baja los seleccionados" usa `dar_baja`, informa el resultado de cada cliente y no envía correos;
  - búsqueda por nombre, apellido y DNI, y filtro por la baja;
  - los enlaces de reserva solo se consultan.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-526 | El alcance del paso 11. |
| D-527 | El admin de ventas. |
| D-528 | El admin de clientes. |
| D-529 | Cómo se prueba. |

**Además, el autor decidió:**
- no crear una clase común de solo lectura: cada admin repite sus tres métodos (opción a);
- si se modifica un cliente desde el admin mientras otro usuario lo da de baja, el cambio se rechaza con la página de error del admin y el cliente sigue dado de baja (opción a de CP-1019);
- anotar como posible mejora que los correos de alta y baja de clientes se manden en segundo plano.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 6 pruebas, las 6 fallan (los modelos no estaban en el admin). | [Pruebas_FRoja_Ventas_39.md](../pruebas/Pruebas_FRoja_Ventas_39.md), [Pruebas_FRoja_Clientes_13.md](../../Clientes/pruebas/Pruebas_FRoja_Clientes_13.md) |
| Implementación | Verificada en una copia. Dos pruebas fallaron por errores propios (el id oculto de los items; el formulario pedido sin `change=True`) y se corrigieron. | — |
| Fase verde | **2331 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_32.md](../pruebas/Pruebas_FVerde_Ventas_32.md), [Pruebas_FVerde_Clientes_11.md](../../Clientes/pruebas/Pruebas_FVerde_Clientes_11.md) |
| Mutación | **33 de 41.** 8 huecos: los filtros, la acción de la baja desde la lista, la búsqueda y el filtro de clientes, y la modificación que reactivaría a un cliente dado de baja. | [Pruebas_Mutacion_Ventas_32.md](../pruebas/Pruebas_Mutacion_Ventas_32.md) |
| Cierre | CP-1013 y CP-1017 ajustados; CP-1018 y CP-1019 nuevos. Cada prueba falla con su mutante. | [Pruebas_Mutacion_Ventas_33.md](../pruebas/Pruebas_Mutacion_Ventas_33.md) |
| Fase verde | **2333 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Ventas_33.md](../pruebas/Pruebas_FVerde_Ventas_33.md) |
| Mutación | **41 de 41.** | [Pruebas_Mutacion_Ventas_33.md](../pruebas/Pruebas_Mutacion_Ventas_33.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/admin.py` | Antes vacío. Los admin de las ventas y de las reservas, con sus items dentro de cada una (`ItemVentaInline`, `ItemReservaInline`), del historial de descuentos y de las órdenes de pago, todos de solo lectura. |
| `apps/clientes/admin.py` | **Nuevo.** El admin de los clientes, con `save_model` (guarda con `Cliente.modificar`) y la acción `dar_de_baja`, y el de los enlaces de reserva, de solo lectura. |
| Pruebas | **Nuevas:** `apps/ventas/tests/test_admin.py` y `apps/clientes/tests/test_admin.py`. |

No hay cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: entrar al admin y revisar las listas de ventas, reservas, historial y órdenes (búsqueda y filtros, y que no se pueda cambiar nada), y en clientes modificar un dato y dar de baja desde la acción. |

## 6. Para tener en cuenta

- **`--limpiar` de los comandos de datos de ejemplo:** con ventas o reservas registradas en la base de desarrollo, `poblar_inventario --limpiar` y `poblar_descuentos --limpiar` fallan. La base no deja borrar productos ni descuentos que ya se usaron. Se dejó así a propósito: protege los registros de dinero.
- **Pendientes anotados:**
  - `ProductoEmpaquetado.modificar` puede pisar el stock (inventario);
  - mandar en segundo plano los correos de alta y baja de clientes (posible mejora).
- **Siguiente:** el paso 12 del plan, el adaptador real de Mercado Pago, que es opcional.
