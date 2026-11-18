# Pruebas — Fase roja 7 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de roles: las pruebas de caja blanca (D-927) |
| **Pruebas** | `apps/roles/tests/test_alta_rol.py` (CP-1657), `apps/roles/tests/test_modificar_rol.py` (CP-1658) y `apps/roles/tests/test_baja_rol.py` (CP-1659), sección 10 |
| **Documentos de pruebas** | [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md) (sección 10) y [PRUEBAS_roles_modelos.md](PRUEBAS_roles_modelos.md) (D-927 y sección 6, el análisis) |
| **Ejecución anterior** | [Pruebas_FRoja_Roles_6.md](Pruebas_FRoja_Roles_6.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (respuestas 286 a 289, 17/11/2026). El código del sistema no cambia. |

---

## 1. Ejecución

Solo los casos nuevos: **4 pruebas (CP-1658 con dos pasos), las 4 pasan.** En el proyecto, con los tres archivos de pruebas completos (`test_alta_rol.py`, `test_modificar_rol.py` y `test_baja_rol.py`): **41 pasan, 0 fallan**; los hooks de pre-commit pasan.

Recorren cuatro caminos que el sistema ya resuelve y que ninguna prueba recorría. Se verificó que detectan una falla: con un cambio en el código que rompe el camino de cada una, fallan ([Pruebas_Mutacion_Roles_10.md](Pruebas_Mutacion_Roles_10.md)).

| Caso | Cambio en el código | Resultado |
|---|---|---|
| CP-1657 | La vista de Aceptar del alta no atrapa el rechazo del alta | Falla |
| CP-1658 | La vista de Aceptar de la modificación no atrapa el rechazo, o no distingue si el rol ya no se puede modificar | Falla |
| CP-1659 | La vista de Aceptar de la baja no atrapa el rechazo de la baja | Falla |

En la primera corrida, CP-1659 falló por la prueba, no por el sistema: tomaba el módulo de las vistas por el nombre `roles` del paquete, que es la vista de la pantalla. Se corrigió la importación; el caso documentado no cambió.

Como el código no cambia, no hay fase verde ni IMPL.
