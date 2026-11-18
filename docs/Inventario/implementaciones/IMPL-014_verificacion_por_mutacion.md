# IMPL-014: verificación por mutación y corrección de CP-52, CP-94 y CP-100

| | |
|---|---|
| **Fecha** | 11/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas: verificación de que las pruebas que pasan fallan por la razón correcta, y corrección de tres casos |
| **Aprobado por** | Autor del proyecto (11/10/2026) |
| **Pruebas** | Verificados: los 155 casos que pasaban en la fase verde 3. Corregidos: CP-52, CP-94 y CP-100 |
| **Documentación** | CU-04 paso 3, CO-02, RF-02 (herencia del fraccionado); D-30, D-49 (bajas) |

**No se modificó código de la aplicación.** Cambiaron `test_models.py` y el documento de pruebas. El reporte de la verificación es nuevo.

---

## 1. Motivo

El autor observó que, en TDD, las pruebas que pasaron al implementar `crear()` habían fallado antes solo porque `crear()` no existía, y no por su propia regla. Se acordó verificarlo después de implementar (opción a), sobre una copia y sin tocar el proyecto real.

---

## 2. Verificación por mutación

Detalle completo en [Pruebas_Mutacion_Inventario_1.md](../pruebas/Pruebas_Mutacion_Inventario_1.md).

- **Copia del proyecto** en el área temporal de trabajo, sin `venv`, `.git` ni `docs`, con su propia base de prueba (`test_gamagestion_mutacion`).
- **102 mutaciones** de `apps/inventario/models.py`, cada una rompiendo una sola regla. 93 hacen el modelo más permisivo y 9 complementarias lo hacen demasiado estricto, para verificar los casos que comprueban que un valor válido se acepta.
- **Ejecución:** las pruebas de modelos con `--no-migrations`, para que la base de prueba refleje la mutación. Se restauró el archivo después de cada una.

| Resultado | Valor |
|---|---|
| Casos que fallan con una mutación de su propia regla | **155 de 155** |
| Mutaciones detectadas | 97 de 102 |
| Hallazgos (reglas implementadas sin prueba que las detecte) | 2 |

**Hallazgos:**
1. **CP-52** no detectaba que el fraccionado dejara de heredar "es expirable": usaba un paquete no expirable. CP-100 tampoco lo verificaba.
2. **Ningún caso** probaba que se rechace dar de baja un fraccionado ya dado de baja (D-49). CP-94 lo probaba solo para el empaquetado.

**Mutaciones no detectadas que no son problemas de las pruebas:**
- **M61** (stock igual al umbral): queda para CP-49.
- **M92**: es equivalente, porque 0 × factor = 0.
- **M93** (la conversión de un precio nulo a 0 en `save()`): ninguna prueba llega a esa línea. Se revisará con `modificar()`.

---

## 3. Correcciones (aprobadas por el autor)

| CP | Cambio en `test_models.py` | Cambio en el documento |
|---|---|---|
| CP-52 | Parametrizado con `paquete_fraccionable` (no expirable) y `paquete_expirable`. Lee el fraccionado de la base antes de comparar. | Descripción, precondición con dos casos, paso y resultado esperado ("en el caso 2, el fraccionado queda registrado como expirable"). |
| CP-100 | Verifica al final `fraccionado.es_expirable is True`. | Referencia a CU-04 paso 3 y resultado esperado ampliado. |
| CP-94 | Parametrizado con `paquete` (TOR001, sin fraccionado) y `paquete_fraccionable` (CLV001). En el segundo caso también intenta dar de baja el fraccionado otra vez. | Descripción, referencias (D-49, D-30), precondición con dos casos, pasos y resultado esperado. |

**Problema durante la corrección:** la primera versión aprobada de CP-94 usaba solo CLV001. Al verificarla en la copia, M88 (sin el rechazo de la baja repetida del empaquetado) dejó de detectarse. El rechazo lo producía el fraccionado ya dado de baja, así que la prueba pasaba por una razón equivocada. Se informó al autor, que eligió la opción de correr CP-94 con los dos paquetes.

---

## 4. Verificación final

| Comprobación | Resultado |
|---|---|
| Suite completa del proyecto | **157 pasan** (155 + el caso expirable de CP-52 + el caso con fraccionado de CP-94), 99 fallan (operaciones no implementadas, sin cambios), 7 omitidas. |
| M66 (herencia de "es expirable") | Ahora la detectan CP-52 (caso expirable) y CP-100 (los dos casos). |
| M90 (baja repetida del fraccionado) | Ahora la detecta CP-94 (caso CLV001). |
| M88, M65, M76, M77 | Se siguen detectando con las pruebas modificadas. |
| `ruff check` del archivo de pruebas | Los dos avisos de línea larga (E501) que ya existían; ninguno nuevo. |

---

## 5. Pendientes

- **M93:** la línea de `ProductoEmpaquetado.save()` que convierte un precio de compra nulo en 0 no la alcanza ninguna prueba. Se revisará al planificar `modificar()`.
- **Desde la próxima operación:** si el autor lo decide, se aplicará el método b (crear primero la operación vacía para ver fallar cada prueba por su regla). Por ahora solo se pidió la verificación a.

---

## 6. Próximo paso

`calcular_estado_stock()` (CP-49, CP-80), con el método a.
