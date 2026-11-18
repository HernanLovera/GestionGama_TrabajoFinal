# Pruebas: verificación por mutación, Descuentos, ejecución 21

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de descuentos: opciones controladas en la base |
| **Pruebas** | `apps/inventario/tests/test_models.py` y `apps/descuentos/tests/test_models.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_21.md](Pruebas_FVerde_Descuentos_21.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado sobre las restricciones de las opciones. Algunas quitan una restricción; otras quitan una opción válida de la lista. Después de cada mutación se corrieron las pruebas de los modelos de inventario y de descuentos, con la base armada a partir del modelo mutado (`--no-migrations`). Una mutación está detectada si algún caso que pasaba antes falla.

Las mutaciones de los dos módulos se corrieron juntas, a pedido del autor. Este registro tiene las de descuentos; las de inventario están en su propio registro.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Caso que falla | Resultado |
|---|---|---|---|---|
| M09 | la base acepta cualquier estado del descuento | CP-592 paso 1 | `test_la_base_rechaza_un_estado_invalido` | Detectada |
| M10 | la base no acepta el estado «Inactivo» | CP-592 paso 2 | `test_la_base_acepta_cada_estado[Inactivo]` (y 70 casos más que usan esa opción) | Detectada |

**2 de 2 detectadas.** Cada una la detecta un caso de CP-592. Las que quitan una opción válida hacen fallar además otros casos que usan esa opción, porque la base ya no la acepta.

## 3. Conclusión

No sobrevive ninguna mutación.
