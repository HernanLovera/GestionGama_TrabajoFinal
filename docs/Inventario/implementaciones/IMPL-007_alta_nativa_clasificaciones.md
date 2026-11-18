# IMPL-007 — Pruebas: alta nativa de Django para las clasificaciones

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas y documento de pruebas (sin cambios en el código de la aplicación) |
| **Aprobado por** | Autor del proyecto (09/10/2026) |
| **Decisión** | D-38 |

---

## 1. Motivo

El autor consultó si Django ya tiene una operación nativa de alta. La tiene: `objects.create()`. Se decidió usarla donde el alta no tiene reglas propias (Categoría, Marca, Modelo, Tamaño), en lugar de escribir un método `crear()` que no agregaría nada. Los productos mantienen `crear()` porque su alta tiene reglas propias: crea el fraccionado, recibe `cod_fraccionable` y completa con 0 los datos vacíos (CU-01, CU-04).

---

## 2. Qué se hizo

| Archivo | Cambio |
|---|---|
| `apps/inventario/tests/test_models.py` | 45 llamadas `X.crear(nombre…)` → `X.objects.create(nombre=…)`. |
| `apps/inventario/tests/conftest.py` | 4 llamadas reemplazadas; comentario inicial actualizado. |
| `docs/pruebas/PRUEBAS_inventario_modelos.md` | Nueva decisión D-38; D-33 y D-34 ajustadas; tabla de operaciones (§4) actualizada; D-38 agregada a las referencias de CP-15, CP-23 y CP-24 y a la matriz de cobertura. |

No cambió ningún caso de prueba (CP-01 a CP-87), ni sus pasos ni sus resultados esperados.

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Sintaxis de los archivos de prueba | Correcta |
| Cambios en el documento de pruebas | Solo los listados arriba (comparación línea por línea) |
| Ejecución de las pruebas | Fase roja: 29 pasan, 40 fallan, 153 con error de preparación. Detalle en [Pruebas_FRoja_Inventario_3](../pruebas/Pruebas_FRoja_Inventario_3.md). |

---

## 4. Hallazgos de la ejecución

| # | Hallazgo | Estado |
|---|---|---|
| 1 | El modelo ya cumple varias reglas de clasificaciones y categorías (CP-15, CP-16, CP-19, CP-23 a CP-27, CP-29, CP-32), implementadas en IMPL-002. | Informativo |
| 2 | El error por nombre repetido se informa como error general (`__all__`) y no en el campo `nombre` (CP-17, CP-28, CP-30), en contra de D-37. | A corregir en la implementación |
| 3 | Las clasificaciones no tienen `dar_baja()` (CP-18, CP-20, CP-31). | A implementar |

---

## 5. Corrección de los reportes de las fases rojas 1 y 2

| | |
|---|---|
| **Problema** | Los reportes `Pruebas_FRoja_Inventario_2.md` y `_3.md` mostraban 84 CP en lugar de 87. |
| **Causa** | El generador de los reportes asociaba cada resultado a su CP solo por el nombre de la función de prueba. Tres pares de pruebas se llaman igual en clases distintas (`test_la_base_rechaza_valores_fuera_de_rango`: CP-14 y CP-85; `test_largo_del_nombre`: CP-16 y CP-41; `test_calcular_estado_stock`: CP-49 y CP-80), así que los resultados de CP-14, CP-16 y CP-49 quedaban registrados bajo CP-85, CP-41 y CP-80. |
| **Alcance** | Solo la atribución de filas a cada CP. Los totales (222 casos y la cantidad de aprobados, fallidos y con error) eran correctos. El reporte 1 no estaba afectado. Las pruebas no tenían errores. |
| **Solución** | El generador asocia cada resultado por clase y función. Además verifica que haya exactamente 87 CP y que todos los resultados queden asignados; si no, se detiene sin escribir el reporte. Los reportes 2 y 3 se regeneraron. |
| **Detectado por** | El autor, al revisar el reporte 3. |

---

## 6. Próximo paso

Implementar las operaciones del dominio y la indicación del campo en los errores de nombre repetido, previa aprobación del autor.
