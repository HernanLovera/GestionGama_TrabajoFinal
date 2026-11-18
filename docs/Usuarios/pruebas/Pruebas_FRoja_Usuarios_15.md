# Pruebas — Fase roja 15 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de usuarios: las pruebas de caja blanca (D-924) |
| **Pruebas** | `apps/usuarios/tests/test_models.py` (CP-1653 y CP-1654, sección 14), `apps/usuarios/tests/test_registro.py` (CP-1652) y `apps/usuarios/tests/test_google.py` (CP-1655 y CP-1656), sección 19 |
| **Documentos de pruebas** | [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (sección 14, D-924 y sección 6, el análisis) y [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (sección 19) |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_14.md](Pruebas_FRoja_Usuarios_14.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (respuestas 273 a 278, 17/11/2026). El código del sistema no cambia. |

---

## 1. Ejecución

Solo los casos nuevos: **7 pruebas (CP-1653 y CP-1654 con dos pasos cada uno), las 7 pasan.** En el proyecto, con los tres archivos de pruebas completos (`test_models.py`, `test_registro.py` y `test_google.py`): **135 pasan, 0 fallan**; los hooks de pre-commit pasan.

Recorren cinco caminos que el sistema ya resuelve y que ninguna prueba recorría. Se verificó que detectan una falla: con un cambio en el código que rompe el camino de cada una, fallan ([Pruebas_Mutacion_Usuarios_24.md](Pruebas_Mutacion_Usuarios_24.md)).

| Caso | Cambio en el código | Resultado |
|---|---|---|
| CP-1652 | La vista de Aceptar del registro no atrapa el rechazo del registro | Falla |
| CP-1653 | La confirmación no atrapa el rechazo del alta de la cuenta | Falla |
| CP-1654 | El registro con Google no atrapa el rechazo de la base, o no distingue la cuenta de Google | Falla |
| CP-1655 | Aceptar del registro con Google no vuelve a controlar los datos | Falla |
| CP-1656 | La vista de Aceptar del registro con Google no atrapa el rechazo del registro | Falla |

En la primera corrida, CP-1652 falló por la prueba, no por el sistema: el registro de la otra persona se simulaba dentro de la transacción de Aceptar y se deshacía con el rechazo. Se corrigió la simulación (la otra persona se registra después del control del formulario, en su propia transacción, como en la realidad); el caso documentado no cambió.

Como el código no cambia, no hay fase verde ni IMPL.
