# Pruebas: verificación por mutación, Inventario, ejecución 23

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de inventario: opciones controladas en la base |
| **Pruebas** | `apps/inventario/tests/test_models.py` y `apps/descuentos/tests/test_models.py` |
| **Fase verde** | [Pruebas_FVerde_Inventario_41.md](Pruebas_FVerde_Inventario_41.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado sobre las restricciones de las opciones. Algunas quitan una restricción; otras quitan una opción válida de la lista. Después de cada mutación se corrieron las pruebas de los modelos de inventario y de descuentos, con la base armada a partir del modelo mutado (`--no-migrations`). Una mutación está detectada si algún caso que pasaba antes falla.

Las mutaciones de los dos módulos se corrieron juntas, a pedido del autor. Este registro tiene las de inventario; las de descuentos están en su propio registro.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Caso que falla | Resultado |
|---|---|---|---|---|
| M01 | la base acepta cualquier tipo de medición | CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_medicion-...]` | Detectada |
| M02 | la base acepta cualquier estado de stock | CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[estado_stock-...]` | Detectada |
| M03 | la base acepta cualquier tipo de producto | CP-591 paso 1 | `test_la_base_rechaza_opciones_invalidas[tipo_producto-...]` | Detectada |
| M04 | la base acepta cualquier tipo de producto en el historial | CP-591 paso 3 | `test_la_base_rechaza_un_tipo_invalido_en_el_historial` | Detectada |
| M05 | la base no acepta el tipo de medición «Peso» | CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_medicion-Peso]` (y 19 casos más que usan esa opción) | Detectada |
| M06 | la base no acepta el estado «Stock bajo» | CP-591 paso 2 | `test_la_base_acepta_cada_opcion[estado_stock-Stock bajo]` (y 11 casos más que usan esa opción) | Detectada |
| M07 | la base no acepta el tipo «Fraccionado» | CP-591 paso 2 | `test_la_base_acepta_cada_opcion[tipo_producto-Fraccionado]` (y 87 casos más que usan esa opción) | Detectada |
| M08 | la base no acepta el tipo «Fraccionado» en el historial | CP-591 paso 4 | `test_la_base_acepta_cada_tipo_en_el_historial[Fraccionado]` (y 87 casos más que usan esa opción) | Detectada |

**8 de 8 detectadas.** Cada una la detecta un caso de CP-591. Las que quitan una opción válida hacen fallar además otros casos que usan esa opción, porque la base ya no la acepta.

## 3. Conclusión

No sobrevive ninguna mutación.
