# Pruebas: verificación por mutación, Descuentos, ejecución 23

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes con ventas simultáneas |
| **Pruebas** | `apps/descuentos/tests`, `apps/inventario/tests/test_models.py`, `apps/inventario/tests/test_historial.py` y `apps/ventas/tests/test_registro.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_23.md](Pruebas_FVerde_Descuentos_23.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas, se aplicó cada mutación por separado sobre lo que agregó D-340 en `asociar_lotes`. Después de cada una se corrieron las pruebas indicadas, deteniéndose en la primera falla (`-x`). Una mutación está detectada si algún caso que pasaba antes falla. Corrió junto con la ejecución 24 de inventario ([Pruebas_Mutacion_Inventario_24.md](../../Inventario/pruebas/Pruebas_Mutacion_Inventario_24.md)).

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Primer CP que la detecta | Resultado |
|---|---|---|---|---|
| L01 | no se bloquea el producto (sin `select_for_update`) | CP-629, CP-630 | CP-629 | Detectada |
| L02 | se bloquea el producto, pero se compara con el que estaba en memoria | CP-629, CP-631 | CP-629 | Detectada |
| L03 | ni bloqueo ni lectura de la base (el código anterior) | CP-629 a CP-631 | CP-629 | Detectada |

**3 de 3 detectadas.**
