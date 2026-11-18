# IMPL-050: modelo del módulo de descuentos (paso 1)

| | |
|---|---|
| **Fecha** | 18 y 19/10/2026 |
| **Módulo** | Gestión de descuentos (modelo); inventario (migración pendiente) |
| **Tipo de cambio** | Pruebas nuevas, fases rojas, implementación (fase verde), verificación por mutación y destrabe del código anterior (paso 0) |
| **Aprobado por** | Autor del proyecto (18 y 19/10/2026): plan del módulo, decisiones, pruebas, implementación, elementos nuevos y corrección de pruebas |
| **Decisiones** | D-147 a D-168 (en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)) |
| **Pruebas** | CP-282 a CP-337 (123 casos) |
| **Documentación** | CU-87 a CU-93, CU-96 a CU-99, CU-119; CO-97, CO-99, CO-101, CO-102, CO-104 a CO-106, CO-108, CO-111, CO-112, CO-135 y sus DSD; RNF-04, RNF-05, RNF-07; modelo relacional |

---

## 1. Qué se resolvió

Los pasos 0 y 1 del plan del módulo (aprobado por el autor el 18/10/2026): el modelo de descuentos, rehecho desde la documentación con TDD (el código anterior no se usó para las pruebas), y el destrabe mínimo del código anterior para que el proyecto siga cargando hasta rehacer sus pantallas.

## 2. Decisiones del autor

Ver la sección 2 del documento de pruebas (D-147 a D-168). Las principales: los nombres del modelo relacional (D-147); días y meses enteros (D-148); la baja lógica, permitida aunque el descuento haya participado en ventas, porque conserva la trazabilidad (D-150, D-163); los días de anticipación de 2 o más (D-153); el estado del descuento por expiración, calculado y activo con "igual o menor" (D-155, D-156); la fecha mínima de un lote, mañana (D-158); la carga de lotes como reemplazo completo al confirmar (D-160); un lote vence el día de su fecha (D-162); el porcentaje vigente calculado con la fecha, sin depender de la tarea diaria, que se ejecutará a las 00:00 (D-165); el precio con descuento con redondeo comercial (D-166).

En la implementación el autor además decidió: mantener `Descuento.validar()` y `Lote.validar()`; escribir directamente el control de baja en cada operación (sin función propia); no combinar errores en el modelo (los muestra juntos el formulario de cada pantalla, como en inventario); juntar en `validar_fecha()` todos los controles de una fecha; escribir `calcular_propuesta_lotes` como un ciclo; y corregir CP-282, CP-290 y CP-296 para comparar los productos por clave.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 56 CP, 123 casos, con su documento y la sección de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md) |
| Fase roja 1 | En el proyecto: las pruebas no cargan (`ImportError`: no existen las clases del modelo relacional). | [Pruebas_FRoja_Descuentos_1.md](../pruebas/Pruebas_FRoja_Descuentos_1.md) |
| Fase roja 2 | En una copia con el esqueleto del modelo (clases y atributos, operaciones vacías): **123 de 123 fallan por su regla**. | [Pruebas_FRoja_Descuentos_2.md](../pruebas/Pruebas_FRoja_Descuentos_2.md) |
| Implementación | Verificada en una copia, presentada al autor y aprobada con sus cambios. Al verificarla aparecieron tres pruebas mal planteadas (comparaban objetos de clases distintas), corregidas con aprobación. | — |
| Fase verde | **819 pasan, 0 fallan, 15 omitidas.** | [Pruebas_FVerde_Descuentos_1.md](../pruebas/Pruebas_FVerde_Descuentos_1.md) |
| Mutación | 91 mutaciones, 88 detectadas; 120 de 123 casos fallan con una mutación de su propia regla. Hallazgos en la sección 5. | [Pruebas_Mutacion_Descuentos_1.md](../pruebas/Pruebas_Mutacion_Descuentos_1.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/models.py` | Rehecho: `Descuento` (nombre, porcentaje, estado, baja; `validar`, `dar_baja`, `porcentaje_vigente`, `precio_con_descuento`), `DescPorPlazo` (fechas, productos; `crear`, `modificar`, `activar`, `desactivar`, `aplica_en`), `DescPorExpiracion` (producto, días de anticipación; `crear`, `modificar`, `aplica_en`, `actualizar_estado`, `unidades_por_cargar`, `asociar_lotes`, `descontar_lotes`, `calcular_propuesta_lotes`, `quitar_lotes_vencidos`) y `Lote` (`validar`), con la función `validar_fecha`. La unicidad del producto del descuento por expiración se controla en el modelo (la condición "no dado de baja" está en la tabla de Descuento y no se puede expresar como restricción de la base). |
| Migraciones de descuentos | `0002_borrar_modelo_anterior` (escrita a mano: borra las tablas anteriores, sin datos, en el orden que acepta PostgreSQL) y `0003_crear_modelo_relacional`. |
| Migración de inventario | `0005_codigo_solo_mayusculas_y_numeros`: el validador del código (D-104) no tenía su migración. No cambia la base. |
| Código anterior de descuentos (paso 0) | Solo renombres en `forms.py`, `tasks.py`, `poblar_descuentos.py` y las tres vistas (`DescPorPlazo`, `DescPorExpiracion`, `nombre_desc`), y la constante `YEAR_REFERENCIA` pasa a `forms.py`. Se rehace en los pasos de pantallas. |
| Pruebas | `apps/descuentos/tests/conftest.py` y `test_models.py` (CP-282 a CP-337). |

## 5. Hallazgos de la verificación por mutación (a decisión del autor)

| Mutación | Regla |
|---|---|
| M43 y M91 | Ningún caso verificaba que un descuento por expiración dado de baja dejara de contar. |
| M62 | Ningún caso verificaba que, al quitar los lotes vencidos, sus unidades no se volvieran a descontar de los lotes. |
| CP-308 | Tres casos sin mutación propia: la validación está duplicada (equivalentes). |

El autor decidió sobre los hallazgos; se resolvieron en [IMPL-051](IMPL-051_hallazgos_del_modelo_de_descuentos.md).

## 6. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) sobre los archivos modificados | Pasan. |
| `pytest --create-db` | **819 pasan, 0 fallan, 15 omitidas** (fase verde 1). |

## 7. Base real

Con autorización del autor (19/10/2026): respaldo `GamaGestion/respaldos/gamagestion_antes_descuentos_20261019.dump` (`pg_dump`, 29 tablas con datos) y `manage.py migrate`, que aplicó inventario 0005 y descuentos 0002 y 0003. El inventario se conserva (93 empaquetados); las tablas de descuentos quedan vacías, con la estructura nueva.
