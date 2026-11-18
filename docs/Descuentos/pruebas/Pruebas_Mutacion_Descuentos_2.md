# Pruebas: verificación por mutación, Descuentos, ejecución 2

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 1, modelo. Las mutaciones que no se detectaban en la verificación 1 |
| **Pruebas** | `apps/descuentos/tests/test_models.py`, con CP-328 y CP-332 ampliados |
| **Fase roja** | [Pruebas_FRoja_Descuentos_3.md](Pruebas_FRoja_Descuentos_3.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_1.md](Pruebas_Mutacion_Descuentos_1.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M62 | las unidades vencidas se vuelven a descontar de los lotes | CP-328 | `test_quitar_lotes_vencidos` | Detectada |
| M91 | un descuento por expiración dado de baja cuenta para el porcentaje vigente | CP-332 | `test_expiracion_dado_de_baja` | Detectada |

## 2. Las demás mutaciones no detectadas en la verificación 1 (decisión del autor)

| Mutación | Decisión |
|---|---|
| M43 | Es la misma regla que M91 (rota en un solo lugar): queda cubierta por el caso nuevo de CP-332 junto con el filtro de la consulta. |
| CP-308 (3 casos) | Se aceptan como equivalentes: la modificación del descuento por expiración valida los datos dos veces. |

## 3. Conclusión

Con la verificación 1, quedan detectadas todas las reglas del modelo de descuentos, salvo las validaciones duplicadas aceptadas como equivalentes.
