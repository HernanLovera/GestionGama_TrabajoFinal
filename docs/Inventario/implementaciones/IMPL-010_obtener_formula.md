# IMPL-010 — `FormulaCalculo.obtener_formula()`

| | |
|---|---|
| **Fecha** | 10/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Implementación de una operación del dominio (fase verde parcial de TDD) y cambio de nombre en las pruebas |
| **Aprobado por** | Autor del proyecto (10/10/2026) |
| **Decisión** | D-54: la operación se llama `obtener_formula()` (antes `vigente()` en las pruebas) |
| **Pruebas que verifica** | CP-06 (fórmula vigente única) y CP-07 (valores por defecto); además, es la base de la fixture `formula` de `conftest.py` |
| **Documentación** | DSD CO-25 (`obtenerFormulaCalculo`); CU-24 paso 2; CU-23; D-09 |

---

## 1. Qué hace

Devuelve la fórmula de cálculo vigente, con los porcentajes de IVA y ganancia con los que se calculan los precios de venta. Existe una sola fórmula. Si todavía no fue registrada, se crea con los valores por defecto: IVA 21 % y ganancia 103 % (D-09).

---

## 2. Qué se hizo

### 2.1 Cambio de nombre en pruebas y documento (`vigente()` → `obtener_formula()`)

| Archivo | Cambio |
|---|---|
| `apps/inventario/tests/conftest.py` | Fixture `formula` (1 lugar). |
| `apps/inventario/tests/test_models.py` | CP-06 (2 lugares) y CP-07 (1 lugar). |
| `docs/pruebas/PRUEBAS_inventario_modelos.md` | Tabla de operaciones (§4). Se agregaron D-53 (que estaba solo en el documento de dependencias) y D-54. |

No se modificaron los registros históricos (reportes de las fases rojas 1 a 3, IMPL-008, IMPL-009), que mencionan `vigente()` porque así se llamaba en esas ejecuciones.

### 2.2 Código

El modelo ya tenía un método que hacía esto con otro nombre (`obtener()`). Se renombró y se actualizó su documentación:

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `obtener()` → `obtener_formula()`, con docstring que referencia CO-25, D-09 y D-54; uso en el cálculo del precio de venta del empaquetado. |
| `apps/inventario/views/formula.py` | 3 usos actualizados. |
| `apps/inventario/views/inventario.py` | 1 uso actualizado. |

```python
@classmethod
def obtener_formula(cls):
    """
    Devuelve la fórmula de cálculo vigente (DSD CO-25, D-54).

    Existe una sola; si todavía no fue registrada, se crea con los valores
    por defecto: IVA 21 % y ganancia 103 % (D-09).
    """
    formula, _ = cls.objects.get_or_create(pk=1)
    return formula
```

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| No quedan usos de `obtener()` | Verificado con búsqueda en `apps/` |
| `ruff check apps/inventario/models.py` | Sin observaciones |
| CP-06 y CP-07 | **Pasan** |
| Suite completa | 34 pasan (antes 29), 125 fallan, 92 con error de preparación (antes 178), 7 omitidas. Detalle en [Pruebas_FVerde_Inventario_1](../pruebas/Pruebas_FVerde_Inventario_1.md). |

Al poder obtener la fórmula, la mayoría de las pruebas que fallaban en la preparación ahora se ejecutan y muestran su fallo propio. Las causas son las operaciones del dominio que faltan (`crear()`, `dar_baja()`, `modificar()`, `aplicar()`) y las funciones de contacto que inventario todavía no importa.

---

## 4. Problemas encontrados

Ninguno.

---

## 5. Próximo paso

Implementar `dar_baja()`. Queda pendiente la consulta sobre cómo informar el error cuando se rechaza una baja (error general, sin campo).
