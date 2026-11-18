# Pruebas: verificación por mutación, Descuentos, ejecución 17

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: corrección del paso 11c-2, la propuesta con dos decimales |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_17.md](Pruebas_FVerde_Descuentos_17.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_16.md](Pruebas_Mutacion_Descuentos_16.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en las vistas, el servicio o la plantilla) y se corrieron las pruebas de la corrección. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la propuesta conserva los decimales del producto | CP-493, CP-494 | `test_la_propuesta_tiene_dos_decimales_como_mucho`, `test_un_lote_del_paquete_que_se_descuenta_entero` | Detectada |
| M02 | la propuesta se deja con cuatro decimales | CP-493, CP-494 | `test_la_propuesta_de_lotes_abre_la_carga_de_lotes`, `test_la_propuesta_tiene_dos_decimales_como_mucho`, `test_un_lote_del_paquete_que_se_descuenta_entero` | Detectada |

**2 de 2 detectadas.**

## 3. Conclusión

Las dos formas de romper la regla (no redondear la cantidad, o dejarla con cuatro decimales) las detectan CP-493 y CP-494, el caso que encontró el autor. El cambio de estilos de las ventanas (D-261) no tiene pruebas automáticas: lo revisa el autor a mano.
