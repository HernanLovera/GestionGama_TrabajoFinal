# IMPL-027: lotes al cambiar el stock de un producto expirable

| | |
|---|---|
| **Fecha** | 14/10/2026 |
| **Módulo** | Gestión de inventario (y punto de contacto en descuentos) |
| **Tipo de cambio** | Pruebas reescritas y nuevas, punto de contacto nuevo (DEP-07d) e implementación del ajuste de lotes, con fase roja → implementación → verde y verificación por mutación |
| **Aprobado por** | Autor del proyecto (14/10/2026) |
| **Decisiones** | D-48, D-52, D-63, D-74, D-76, D-77 (nueva) |
| **Pruebas** | CP-103, CP-104, CP-105, CP-112 (reescritos); CP-126 (nuevo); CP-127 (nuevo, integración omitida) |
| **Documentación** | CU-02, CU-05, CU-91, RNF-07, DEP-07b, DEP-07d |

---

## 1. Problema y acuerdos

CP-103 a CP-105 se habían escrito al principio y esperaban cosas que ya no aplicaban; por ejemplo, el aviso desde `aumentar_stock()`, que se acordó que no avisa. Además, fallaban porque inventario no importaba la función de contacto (DEP-07b).

| Tema | Decisión del autor |
|---|---|
| Regla general (**D-77**) | Las unidades de un expirable con descuento por expiración siempre están cargadas en lotes. Si su stock **aumenta** (por cualquier motivo, también a mano), se pide la carga de lotes (CU-91, DEP-07b). Si **disminuye** (por cualquier motivo, también a mano), se descuenta esa cantidad de sus lotes desde el que vence primero (DEP-07d, nuevo). |
| Excepciones | El fraccionamiento (sus lotes los resuelve DEP-07c, D-74) y el alta (D-76). |
| Dónde | Como condición al guardar (empaquetado y fraccionado), igual que la reposición. |
| Falla del aviso | La operación se deshace (D-48), a diferencia de la reposición. |
| Producto sin descuento | Inventario avisa igual cuando un expirable cambia de stock; descuentos no hace nada si no hay descuento. Aceptado porque el aviso es poco frecuente y no tiene riesgo. |
| Transacción en el `save()` del empaquetado | Se mantiene como **protección sin prueba directa**: hoy toda operación que guarda un empaquetado ya tiene su propia transacción (mismo criterio que D-63). |

**Riesgo transitorio informado al autor:** mientras el módulo de descuentos no esté implementado, sus funciones de contacto siempre fallan. En la aplicación real, dar de alta un expirable (ya desde IMPL-013), fraccionarlo o modificar su stock fallan hasta que exista ese módulo. En las pruebas no se nota porque se simulan.

---

## 2. Qué se hizo

### 2.1 Punto de contacto (`apps/descuentos/servicios.py`)
- **DEP-07d nuevo:** `descontar_unidades_de_lotes(producto, cantidad)`.
- **DEP-07b:** se aclaró en su documentación que no se usa para el fraccionamiento.

### 2.2 Implementación (`apps/inventario/models.py`)

| Cambio | Detalle |
|---|---|
| Imports | `solicitar_carga_de_lotes` (DEP-07b) y `descontar_unidades_de_lotes` (DEP-07d). |
| `ProductoEmpaquetado.save(..., ajustar_lotes=True)` | El guardado, la propagación, el ajuste de lotes y el registro de la reposición quedan dentro de una transacción. Si `ajustar_lotes`, el producto es expirable y había stock anterior: si el stock aumentó, pide la carga; si disminuyó, descuenta la diferencia. |
| `ProductoFraccionado.save(..., ajustar_lotes=True)` | Lee el stock anterior y hace el mismo ajuste, también dentro de una transacción. |
| `descontar_stock()` y `aumentar_stock()` | Guardan con `ajustar_lotes=False` (fraccionamiento, DEP-07c). Su documentación advierte que no se reutilicen para otras variaciones de stock (por ejemplo, ventas). |
| `modificar()` (empaquetado y fraccionado) | Recargan el objeto ante **cualquier** error, no solo los de validación, para cubrir la falla de descuentos. |

**Diferencia con lo aprobado:** al implementar se escribió primero el ajuste como un método nuevo (`ajustar_lotes()`), para no repetirlo en las dos clases. No había sido aprobado, así que se volvió a la forma aprobada: el bloque dentro de cada `save()`.

### 2.3 Pruebas

| CP | Qué verifica |
|---|---|
| CP-103 | Aumento manual de stock (empaquetado 40 → 60, fraccionado 0 → 5): pide la carga una vez y no descuenta. |
| CP-104 | Disminución manual (empaquetado 40 → 25, se descuentan 15; fraccionado 10 → 4, se descuentan 6). |
| CP-105 | No ajustan lotes por esta vía: modificar sin cambiar el stock, producto no expirable, alta y fraccionar. |
| CP-126 | Si falla el aviso, la modificación se deshace (empaquetado: carga y descuento; fraccionado: carga y descuento), en el objeto y en la base. |
| CP-112 / CP-127 | Integración con descuentos real (omitidas, D-52): aumento manual del fraccionado y disminución manual del empaquetado. |

En CP-105, el caso "no expirable" usa un producto nuevo (CLV001), porque la fixture `paquete` repetiría el código de `paquete_expirable`.

### 2.4 Documentación del proyecto
- **Documento de pruebas:**
  - los casos y D-77;
  - el título de la sección 18 ("Lotes al cambiar el stock de un expirable");
  - en §8, los cambios a CU-02, CU-05, CU-91 y RNF-07.
- **`Dependencias_externas_inventario.md`:** DEP-07b actualizado, DEP-07d y sus casos.

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_17](../pruebas/Pruebas_FRoja_Inventario_17.md)), con las funciones importadas sin lógica | CP-103, CP-104 y CP-126 fallaron por su regla ("se llamó 0 veces", `DID NOT RAISE`). CP-105 pasó, porque verifica que **no** se avise. |
| Fase verde 16 ([Pruebas_FVerde_Inventario_16](../pruebas/Pruebas_FVerde_Inventario_16.md)), con la implementación | **288 pasan, 0 fallan**, 12 omitidas. |
| Mutaciones en la copia del proyecto | Se detectaron la mayoría. Aparecieron **dos huecos**: (1) en CP-104, el caso 40 → 20 no distinguía el código correcto de uno que avisara el stock nuevo en lugar de la diferencia; (2) nada probaba que, si falla el aviso al modificar el **fraccionado**, la modificación se deshaga. Su única protección es la transacción del `save()`, y quitarla no lo detectaba ninguna prueba. |
| Corrección (aprobada por el autor) | CP-104: 40 → 25. CP-126: dos casos del fraccionado. |
| Fase verde 17 ([Pruebas_FVerde_Inventario_17](../pruebas/Pruebas_FVerde_Inventario_17.md)) | **290 pasan, 0 fallan**, 12 omitidas. |
| Nueva verificación de mutaciones | Los dos huecos quedaron cubiertos. Sigue sin detectarse la transacción del `save()` del empaquetado, como protección acordada. |
| `ruff check` | Sin observaciones en `models.py` ni en `descuentos/servicios.py`. |

| Mutación | Detectada por |
|---|---|
| Avisa aunque no sea expirable | CP-105 (no expirable) |
| El alta cuenta como cambio de stock | Error de preparación en todas las pruebas que dan de alta un expirable con stock |
| Avisa aunque el stock no cambie | CP-105 (sin cambio de stock) |
| Fraccionar no excluye los lotes (paquete o fraccionado) | CP-105 (fraccionar), CP-122 |
| `modificar()` solo recarga ante errores de validación | CP-126 |
| Descuenta el stock nuevo en lugar de la diferencia | CP-104 (los dos casos, tras la corrección) |
| Guardado del fraccionado sin transacción | CP-126 (casos del fraccionado, tras la corrección) |
| Guardado del empaquetado sin transacción | No se detecta: protección acordada |

---

## 4. Problemas encontrados

| Problema | Solución |
|---|---|
| Método `ajustar_lotes()` escrito sin aprobación. | Se volvió al bloque aprobado dentro de cada `save()`. |
| El script de mutaciones solo contaba las pruebas `FAILED`, no las que fallan en la preparación (`ERROR`). | Se corrigió para contar las dos. |
| Dos huecos en las pruebas, encontrados por mutación. | Corregidos con aprobación del autor (sección 3). |

---

## 5. Estado del modelo de inventario

**Todas las operaciones del modelo están implementadas.** Pasan los 290 casos. Los 12 omitidos son las integraciones con módulos que todavía no existen (pedidos, proveedores, ventas, descuentos), y se habilitan cuando se implementen.

## 6. Próximo paso

A definir por el autor. Quedan pendientes fuera del modelo:
- adaptar formularios, vistas, plantillas, admin y comandos de inventario (rotos desde IMPL-002);
- los helpers sin respaldo en la documentación (`validar_codigo`, `CERO`, `admite_stock_decimal()`, `nivel`, `PROFUNDIDAD_MAXIMA`, `formatear_decimal`, `calcular_precio_compra()`, etc.);
- las correcciones pendientes de la documentación del TF (§8).
