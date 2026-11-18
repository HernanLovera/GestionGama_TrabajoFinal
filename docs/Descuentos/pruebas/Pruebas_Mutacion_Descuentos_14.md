# Pruebas: verificación por mutación, Descuentos, ejecución 14

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: corrección del paso 11b, la fecha del lote en un calendario |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_14.md](Pruebas_FVerde_Descuentos_14.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_13.md](Pruebas_Mutacion_Descuentos_13.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en el formulario o en la ventana) y se corrieron las pruebas de los lotes. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la fecha se pide en un campo de texto, no en un calendario | CP-472 | `test_la_fecha_se_elige_en_un_calendario` | Detectada |
| M02 | el calendario ofrece días pasados | CP-472 | `test_la_fecha_se_elige_en_un_calendario` | Detectada |
| M03 | el calendario no conserva la fecha elegida | CP-472 | `test_la_fecha_se_elige_en_un_calendario` | Detectada |
| M04 | se acepta una fecha que no viene como la envía el calendario | CP-461 | `test_un_lote_invalido_se_informa_en_su_campo` | Detectada |
| M05 | se acepta una fecha pasada | CP-461 | `test_un_lote_invalido_se_informa_en_su_campo` | Detectada |
| M06 | un lote que vence hoy se rechaza | CP-462 | `test_valores_limite_validos` | Detectada |

**6 de 6 detectadas.**

## 3. Conclusión

Las seis reglas de la corrección quedan detectadas por un caso de su propia regla: el calendario, su primer día y la fecha conservada (CP-472), el formato y la fecha pasada (CP-461) y el lote que vence hoy (CP-462). La posición del aviso de la tabla es visual y la revisa el autor a mano.
