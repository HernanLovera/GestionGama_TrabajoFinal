# Pruebas — Fase verde 11 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de clientes: el admin (paso 11 del plan de ventas) |
| **Pruebas** | `apps/clientes/tests/test_admin.py` (CP-1015 a CP-1019), dentro de la suite completa |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_13.md](Pruebas_FRoja_Clientes_13.md) |
| **Corridas conjuntas** | [Pruebas_FVerde_Ventas_32.md](../../Ventas/pruebas/Pruebas_FVerde_Ventas_32.md) (la implementación) y [Pruebas_FVerde_Ventas_33.md](../../Ventas/pruebas/Pruebas_FVerde_Ventas_33.md) (después de la mutación); la mutación de los dos admin, en [Pruebas_Mutacion_Ventas_32.md](../../Ventas/pruebas/Pruebas_Mutacion_Ventas_32.md) y [Pruebas_Mutacion_Ventas_33.md](../../Ventas/pruebas/Pruebas_Mutacion_Ventas_33.md) |

---

## 1. Resultado

| Corrida | Casos de clientes | Resultado | Todo el proyecto |
|---|---|---|---|
| Con la implementación | CP-1015 a CP-1017 | PASARON | 2331 pasan, 6 omitidas, 0 fallan |
| Después de la mutación (CP-1017 ajustado; CP-1018 y CP-1019 nuevos) | CP-1015 a CP-1019 | PASARON | 2333 pasan, 6 omitidas, 0 fallan |

Cobertura de `apps/clientes/admin.py`: 100 %.
