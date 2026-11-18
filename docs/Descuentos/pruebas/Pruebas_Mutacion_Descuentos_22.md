# Pruebas: verificación por mutación, Descuentos, ejecución 22

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de descuentos: reparto de las unidades entre los descuentos |
| **Pruebas** | `apps/ventas/tests` y `apps/descuentos/tests/test_servicios.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_22.md](Pruebas_FVerde_Descuentos_22.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas del paso 2, se aplicó cada mutación por separado: un cambio chico en una regla de `repartir_en_descuentos`, de `Venta.armar` o de `Venta.registrar`. Después de cada mutación se corrieron las pruebas del modelo de ventas y las de los servicios de descuentos (45 mutaciones; las de los dos módulos corrieron juntas). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | CP que la detectan | Resultado |
|---|---|---|---|---|
| R01 | a un producto dado de baja se le aplican descuentos | CP-594 | CP-594 (1 casos) | Detectada |
| R02 | entre plazos empatados se aplica el creado último | CP-597 | CP-597 (2 casos) | Detectada |
| R03 | se aplican plazos fuera de plazo o inactivos | CP-594 | CP-594, CP-623 (3 casos) | Detectada |
| R04 | entre plazos no se elige el de mayor porcentaje | CP-596 | CP-596, CP-619, CP-623 (3 casos) | Detectada |
| R05 | los lotes vencidos cuentan para la expiración | CP-600 | CP-600 (1 casos) | Detectada |
| R06 | el lote que vence a tantos días como la anticipación no cuenta | CP-600 | CP-600 (1 casos) | Detectada |
| R07 | en el empate predomina el plazo | CP-602 | CP-602 (1 casos) | Detectada |
| R08 | la expiración se aplica a más unidades que las pedidas | CP-598 | CP-598, CP-599 (2 casos) | Detectada |
| R09 | se pierden las unidades fuera de los lotes por vencer | CP-598 | CP-598, CP-600, CP-602, CP-604, CP-607, CP-621 (7 casos) | Detectada |
| R10 | el resto no lleva el mejor plazo | CP-598 | CP-598, CP-602 (2 casos) | Detectada |
| R11 | se aplica una expiración dada de baja | CP-603 | CP-603 (1 casos) | Detectada |
| R12 | la expiración sin lotes por vencer da una parte vacía | CP-603 | CP-603, CP-625 (2 casos) | Detectada |

**12 de 12 detectadas.**

No sobrevive ninguna mutación.
