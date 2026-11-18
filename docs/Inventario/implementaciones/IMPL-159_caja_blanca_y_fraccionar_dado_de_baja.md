# IMPL-159: La caja blanca de inventario y el fraccionamiento de un producto dado de baja mientras tanto

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas de caja blanca (plan de pruebas del TF) y la corrección del defecto que encontraron, con TDD |
| **Aprobado por** | Autor del proyecto (16/11/2026): las respuestas 208 a 222 (qué es caja blanca, las cinco operaciones, la limpieza previa, el rechazo del fraccionamiento), las pruebas, los documentos y la corrección del modelo |
| **Decisiones** | D-910 (las pruebas de caja blanca) y D-911 (el rechazo), en [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md); el análisis, en su sección 9 |
| **Pruebas** | CP-1632 (modelo); CP-1631, CP-1633, CP-1634 y CP-1635 (pantallas) |
| **Registros** | [Fase roja 48](../pruebas/Pruebas_FRoja_Inventario_48.md), [fase verde 50](../pruebas/Pruebas_FVerde_Inventario_50.md), [mutación 32](../pruebas/Pruebas_Mutacion_Inventario_32.md). Antes: [limpieza 1](../pruebas/Pruebas_Limpieza_Inventario_1.md) (D-908, D-909) |

---

## 1. Qué se hizo

- **Análisis de caja blanca** de las cinco operaciones más complejas: fraccionar, el alta del empaquetado, la fórmula con el recálculo, la baja y la carga de lotes. Para cada una se armó el grafo y sus caminos independientes, y se verificó con la cobertura de cada prueba qué caso recorre cada camino.
  - **La fórmula, la baja y los lotes:** todos sus caminos ya estaban recorridos.
  - **Fraccionar y el alta:** se encontraron caminos sin recorrer. Se escribieron cuatro casos para ellos, con el resultado esperado de la documentación.
  - **Un defecto:** el análisis encontró el de D-911.
- **El defecto.**
  - **Qué pasaba:** el fraccionamiento controlaba la baja con el producto leído antes. Si otro usuario lo daba de baja en el medio, se fraccionaba igual, y al guardarse el paquete volvía a quedar **activo**, con su fraccionado dado de baja pero con stock.
  - **Cómo quedó:** ahora se rechaza con &quot;No se puede fraccionar: el producto está dado de baja.&quot;, sin cambiar nada. La ventana muestra el error.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `ProductoEmpaquetado.fraccionar`: con el paquete y su fraccionado bloqueados, lee de la base también la baja (no solo el stock) y rechaza si el paquete está dado de baja. El control de la baja que estaba al principio, antes de bloquear, se quita: quedó redundante (mutante equivalente B05; respuesta 223). El docstring explica por qué se lee la baja. |
| `apps/inventario/tests/test_models.py` | CP-1632. |
| `apps/inventario/tests/test_vistas_fraccionar.py` | Sección 27: CP-1631 y CP-1633. |
| `apps/inventario/tests/test_vistas_alta_producto.py` | Sección 27: CP-1634 y CP-1635. |
| Documentos | D-910, D-911, los cinco casos, la sección 9 (el análisis) y el cambio al CU-25 en la sección 8.4 del documento de modelos; fuera del proyecto, `Extras/Cambios_pendientes_documentacion3.md`. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 48 | Fallan CP-1632 y CP-1633 (el defecto); pasan CP-1631, CP-1634 y CP-1635, que detectan su mutante. |
| Fase verde 50: inventario y los archivos de otros módulos que fraccionan | **1241 pasan, 0 fallan, 5 omitidas.** |
| Mutación 32 | 4 de 5 detectados; B05 era equivalente y, por decisión del autor, se quitó del código el control redundante. |
| Después de quitarlo | Las 152 pruebas de fraccionar (inventario y ventas) pasan, 1 omitida. |
| Pre-commit | Sin problemas. |

## 4. Pendiente

- Nada. La pregunta 223 se resolvió quitando el control redundante.
