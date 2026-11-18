# IMPL-054: pantalla de descuentos (paso 3)

| | |
|---|---|
| **Fecha** | 19 y 20/10/2026 |
| **Módulo** | Gestión de descuentos (vista, plantillas y modelo); usuarios (permiso); menú lateral |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en copias), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19 y 20/10/2026): decisiones, pruebas, implementación, el método `precio_rebajado(producto)` en `Descuento` y el caso agregado por la mutación |
| **Decisiones** | D-182 a D-189 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-352 a CP-368 (pantalla, 35 casos) y CP-369 (modelo, 1 caso) |
| **Documentación** | CU-94, CU-95; RNF-04, RNF-05; RF-20, RF-21; D-155, D-162, D-166 |

---

## 1. Qué se resolvió

El paso 3 del plan del módulo: la pantalla de descuentos, con la lista de los descuentos que no están dados de baja en dos pestañas (por plazo y por expiración), el filtro por estado (CU-94) y la búsqueda por nombre (CU-95). La pantalla anterior usaba los nombres del modelo viejo y no funcionaba desde el paso 1.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas de las pantallas (D-182 a D-189). Las principales: el permiso `descuentos.ver_descuentos` (D-182); las dos pestañas, con los filtros aplicados dentro de la elegida (D-183); las columnas de la pantalla anterior, con el precio rebajado calculado con el porcentaje de ese mismo descuento (D-184); el estado guardado y la búsqueda sin botón (D-185, D-186); la lista no modifica datos (D-188).

En la implementación el autor además decidió: el precio rebajado como método de `Descuento` (la clase padre), que recibe el producto, para que lo usen los dos tipos (el de plazo, con cada uno de sus productos, en el paso 8); y que la vista le entregue a la plantilla lo que ella no puede calcular (el indicador de la duración, que depende de la fecha del día, y el precio rebajado de cada fila).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 17 CP de pantalla con su documento nuevo y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md) |
| Fase roja | En una copia con la vista vaciada: **33 de 36 casos fallan por su regla**; los 3 que pasan lo hacen porque la vista vacía no muestra nada. | [Pruebas_FRoja_Descuentos_5.md](../pruebas/Pruebas_FRoja_Descuentos_5.md) |
| Implementación | Verificada en una copia y aprobada con el método en la clase padre. | — |
| Mutación | 23 mutaciones; en la primera corrida, 22 detectadas. Hallazgo M10 (redondeo del precio rebajado): el autor aprobó CP-369, que se vio fallar con esa mutación. Con el caso, 23 de 23. | [Pruebas_Mutacion_Descuentos_4.md](../pruebas/Pruebas_Mutacion_Descuentos_4.md) |
| Fase verde | **863 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Descuentos_4.md](../pruebas/Pruebas_FVerde_Descuentos_4.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/views/descuentos.py` | Rehecha: permiso, pestaña (una desconocida muestra la de plazo), descuentos no dados de baja del tipo de la pestaña con la cantidad de productos o de lotes, filtro por estado (un valor desconocido no restringe) y por nombre, orden por nombre, 15 por página; con HTMX devuelve solo la tabla. Ya no quita los lotes vencidos. Sin sus funciones auxiliares anteriores (`_aplicar_filtros`, `_querystring_sin_pagina`, `_leer`). |
| `apps/descuentos/models.py` | `Descuento.precio_rebajado(producto)`. |
| `descuentos.html` | Pestañas como enlaces normales; estados "Activo" e "Inactivo"; sin el botón "Buscar" ni el contador de arriba (el total queda al pie de la tabla, que es lo que se actualiza al filtrar). |
| `_tabla_plazo.html`, `_tabla_expiracion.html` | Campos del modelo nuevo; fechas "01/01"; indicador con sus tres textos; "10 días"; precios con dos decimales; tipo "Empaquetado" o "Fraccionado"; total al pie en singular o plural. Los botones de cada fila siguen apuntando a las vistas anteriores hasta rehacerse en su paso. |
| `apps/usuarios/servicios.py` | Permiso `descuentos.ver_descuentos` (gerente y empleado). |
| `templates/partials/sidebar.html` | El botón "Descuentos" solo con ese permiso. |
| Pruebas | `apps/descuentos/tests/test_vistas_descuentos.py` (nuevo) y CP-369 en `test_models.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **863 pasan, 0 fallan, 9 omitidas** (fase verde 4). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-352 a CP-368 ([PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) y CP-369 ([PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)), aprobados a partir de la fase verde 4.

## 7. Próximo paso

El paso 4 del plan: el alta del descuento por plazo (CU-87).
