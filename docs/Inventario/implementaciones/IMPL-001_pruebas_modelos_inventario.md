# IMPL-001 — Pruebas de los modelos de Inventario y limpieza de tests anteriores

| | |
|---|---|
| **Fecha** | 04/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas (etapa previa a la implementación del modelo) |
| **Aprobado por** | Autor del proyecto (04/10/2026) |
| **Documento de pruebas** | [`docs/pruebas/PRUEBAS_inventario_modelos.md`](../pruebas/PRUEBAS_inventario_modelos.md) |

---

## 1. Qué se hizo

### 1.1 Archivos agregados o reemplazados

| Archivo | Acción | Descripción |
|---|---|---|
| `apps/inventario/tests/test_models.py` | Reemplazado | 119 pruebas (183 casos) de los modelos de inventario, trazables a CU, contratos, requisitos, MR y decisiones del autor (D-01 a D-26). |
| `apps/inventario/tests/conftest.py` | Reemplazado | Fixtures con los nombres de atributos del MR (`cod_producto`, `cant_stock`, `producto_origen`) y nuevas fixtures (`datos_empaquetado`, `paquete_por_peso`, `fraccionado_por_peso`). |
| `docs/pruebas/PRUEBAS_inventario_modelos.md` | Agregado | Documento de pruebas: estrategia, casos, trazabilidad, verificación previa y cambios a realizar en la documentación del TF. |
| `docs/modelo_relacional.dbml` | Agregado (antes, en la misma sesión) | Modelo relacional en DBML, con las columnas `baja` validadas por el autor. |

### 1.2 Archivos eliminados (decisión D-24)

Todos los tests anteriores se eliminaron porque se reemplazan por pruebas nuevas trazables a la documentación del proyecto.

| App | Archivos eliminados |
|---|---|
| `descuentos` | `tests/conftest.py`, `tests/test_forms.py`, `tests/test_models.py`, `tests/test_servicios.py`, `tests/test_tasks.py`, `tests/test_views.py` |
| `inventario` | `tests/test_bloqueo.py`, `tests/test_forms.py`, `tests/test_views.py` (además de `conftest.py` y `test_models.py`, reemplazados) |
| `usuarios` | `tests/test_managers.py`, `tests/test_models.py`, `tests/test_views.py` |
| `ventas` | `tests.py` (archivo vacío que genera Django por defecto) |

Se conservaron los `__init__.py` de las carpetas `tests/`.

### 1.3 Lo que NO se modificó

- `apps/inventario/models.py` y las migraciones: se implementan en la siguiente etapa, con aprobación del autor.
- La base de datos de desarrollo: no se borraron datos. El borrado (D-25) se hará en la etapa de implementación, con confirmación previa.
- Formularios, vistas, plantillas y las otras apps.

---

## 2. Proceso seguido

1. Revisión de `apps/inventario/models.py` contra el modelo relacional, los CU, los contratos y los requisitos. Se identificaron 26 diferencias y contradicciones, que el autor resolvió (decisiones D-01 a D-26, registradas en el documento de pruebas).
2. Escritura de las pruebas en una carpeta temporal, fuera del proyecto.
3. Verificación de las pruebas en una **copia** del proyecto:
   - contra el código actual → fallan (esperado);
   - contra un prototipo del modelo con los cambios → pasan las 183. Esto confirma que son coherentes y se pueden cumplir.
4. Consulta de solo lectura a la base de desarrollo para detectar datos incompatibles con las reglas nuevas (resultado: los 72 códigos de producto tienen guion; no requiere acción porque los datos se borrarán).
5. Presentación al autor y aprobación.
6. Eliminación de los tests anteriores y copia de los archivos aprobados al proyecto.

---

## 3. Estado de la suite al finalizar

Ejecución en el proyecto: `pytest --create-db`

| Resultado | Cantidad |
|---|---|
| Aprobadas | 36 |
| Fallidas | 87 |
| Con error | 60 |

**Es el estado esperado.** Los modelos todavía no tienen los cambios: las pruebas fallan porque verifican el comportamiento acordado y no el actual, y los errores se producen porque las fixtures ya usan los nombres de atributos nuevos (`cod_producto`, `cant_stock`, `producto_origen`). Las 36 que pasan cubren comportamiento que no cambia (por ejemplo, `formatear_decimal` y el cálculo del factor de la fórmula).

---

## 4. Problemas y errores encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | El documento (TF) no incluye el modelo relacional: solo un enlace a dbdiagram.io, que no se puede leer sin JavaScript. | El autor proporcionó el DBML y una imagen; se guardó en `docs/modelo_relacional.dbml` con las columnas `baja` de la imagen. |
| 2 | El DBML difería de la imagen (faltaban columnas `baja`). | El autor validó la versión de la imagen. |
| 3 | La prueba de migraciones (`makemigrations --check`) ejecutaba las comprobaciones de sistema de Django, que cargan los formularios. Estos usan los nombres anteriores y fallaban. | La prueba PM-07 usa `skip_checks=True`, para verificar solo las migraciones de inventario. |
| 4 | Al decidir que `save()` valide siempre (D-22), las pruebas de restricciones de base de datos ya no podían usar `save()`, porque el modelo frenaba el dato antes. | Se agregó la función `escribir_sin_validar()` (usa `QuerySet.update()`) y se usa `bulk_create()`, que escriben directo en la base. |
| 5 | En el prototipo, la migración que movía `estado_stock` a la clase padre fallaba por choque de nombres entre la clase padre y la hija. | Se renombra primero el campo de la clase hija. Como los datos se borrarán (D-25), la migración definitiva podrá simplificarse en la etapa de implementación. |
| 6 | Las pruebas anteriores citaban CU con una numeración distinta a la del TF. | Las nuevas usan la numeración del TF (D-26). |

---

## 5. Próximos pasos

1. Implementar los cambios en `apps/inventario/models.py` y su migración (prototipo ya verificado), previa aprobación del autor.
2. Borrar los datos de la base de desarrollo (D-25), previa confirmación del autor.
3. Ejecutar la suite: se espera que las 183 pruebas pasen.
4. Adaptar formularios, vistas, plantillas, admin y comandos de carga de inventario, con sus propias pruebas.
5. Actualizar la documentación del TF según la sección 9 del documento de pruebas (a cargo del autor).
