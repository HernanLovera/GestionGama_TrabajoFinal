# Pruebas — Fase verde 8 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: anular la venta (paso 4) |
| **Pruebas** | Todas las del proyecto; detalle de CP-654 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_11.md](Pruebas_FRoja_Ventas_11.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código: se agregó CP-654. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1676** |
| Pasaron (`.`) | **1669** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Caso CP-654

| CP | Prueba | Resultado |
|---|---|---|
| CP-654 | `TestAnularLaVenta::test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos[razon]` | PASÓ |
| CP-654 | `TestAnularLaVenta::test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos[notas]` | PASÓ |
| CP-654 | `TestAnularLaVenta::test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos[plazo]` | PASÓ |
| CP-654 | `TestAnularLaVenta::test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos[ya_anulada]` | PASÓ |
| CP-654 | `TestAnularLaVenta::test_si_se_rechaza_la_venta_en_memoria_vuelve_a_sus_datos[leida_antes]` | PASÓ |

**Interpretación.** Los 5 casos pasan y el resto del proyecto sigue pasando. Las 7 omitidas son las mismas de las ejecuciones anteriores.
