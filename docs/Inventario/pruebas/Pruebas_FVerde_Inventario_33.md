# Pruebas — Fase verde 33 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento. Casos agregados por la verificación por mutación 14 |
| **Pruebas** | Todas las del proyecto; detalle de CP-253 y CP-257 |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 16) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_32.md](Pruebas_FRoja_Inventario_32.md) |
| **Cambio previo a esta ejecución** | En la implementación, el detalle de la notificación dice siempre "unidades" (se quitó el singular "1 unidad": no tiene sentido fraccionar un paquete de una sola unidad). Se ampliaron CP-253 y CP-257 (IMPL-045). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **685** |
| Pasaron (`.`) | **671** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **14** |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) |

## 2. Resultado de los casos agregados

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]` | `.` | PASÓ |
| CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar[1-fraccionar 1 paquete de "caja de clavos 2 pulgadas"]` | `.` | PASÓ |

**Interpretación.** Los casos nuevos, que fallaban en la copia de la fase roja 32, pasan con la implementación del paso 7. El resto no cambió.
