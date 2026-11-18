# Pruebas — Fase roja 5 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 3, el alta, la modificación y la baja (D-809 a D-823) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_abm.py` (CP-1457 a CP-1483), los ajustes de `test_vistas_proveedores.py` (CP-1445, CP-1446), de roles y de usuarios (CP-1032, CP-1033, CP-1061, CP-1067, CP-1126) y CP-1484 |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_2.md](Pruebas_Mutacion_Proveedores_2.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documento, aprobados por el autor (14/11/2026). |

---

## 1. Ejecución

En el proyecto, sin cambios en el código: las pruebas de proveedores (pantallas), roles (`test_models.py`, `test_admin.py`) y los servicios de usuarios.

## 2. Resultado

| Dato | Valor |
|---|---|
| Ejecuciones | 154 |
| Fallaron | **42** |
| Pasaron | 112 |

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| El alta, la modificación y la baja (CP-1457 a CP-1483) | 34 | `NoReverseMatch`: no existen las direcciones de las operaciones. |
| El empleado no ve los botones (CP-1458 paso 2) | 1 | El empleado todavía ve &quot;Agregar proveedor&quot;, modificar y dar de baja. |
| Los permisos del sistema (CP-1032, CP-1033, CP-1061, CP-1067, CP-1126) y la migración (CP-1484) | 5 | No existen los permisos `proveedores.alta_proveedor`, `modificar_proveedor` y `baja_proveedor` ni la migración `0006`. |
| Las pestañas de los pasos 7 y 12 (CP-1443, CP-1444) | 2 | Esperado (D-799). |

**Lo que pasa, y por qué está bien:** CP-1445 y CP-1446 con sus ajustes (D-823) y el resto de las pruebas de roles y usuarios, que no cambian.

**Próximo paso:** [Pruebas_FRoja_Proveedores_6.md](Pruebas_FRoja_Proveedores_6.md), con las direcciones y vistas vacías, para ver cada caso fallar por su regla.
