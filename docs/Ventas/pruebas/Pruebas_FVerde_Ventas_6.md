# Pruebas — Fase verde 6 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: historial de descuentos al registrar la venta (paso 3) |
| **Pruebas** | Todas las del proyecto; detalle de CP-644 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_9.md](Pruebas_FRoja_Ventas_9.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código: se agregó CP-644 (D-345). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1652** |
| Pasaron (`.`) | **1645** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Caso CP-644

| CP | Prueba | Resultado |
|---|---|---|
| CP-644 | `TestHistorialDeDescuentos::test_un_descuento_renombrado_se_registra_con_su_nombre_nuevo` | PASÓ |

**Interpretación.** CP-644 pasa y el resto del proyecto sigue pasando. Las 7 omitidas son las mismas de las ejecuciones anteriores.
