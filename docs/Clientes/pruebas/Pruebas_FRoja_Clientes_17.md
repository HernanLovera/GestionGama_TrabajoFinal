# Pruebas — Fase roja 17 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de clientes: las pruebas de caja blanca (D-921) |
| **Pruebas** | `apps/clientes/tests/test_vistas_abm.py` (CP-1650) y `apps/clientes/tests/test_reserva_cliente.py` (CP-1651), sección 19 |
| **Documentos de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (sección 19) y [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (D-921 y sección 6, el análisis) |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_16.md](Pruebas_FRoja_Clientes_16.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (respuestas 263 a 265, 17/11/2026). El código del sistema no cambia. |

---

## 1. Ejecución

En el proyecto, solo los casos nuevos: **2 pruebas, las 2 pasan.**

Recorren dos caminos que el sistema ya resuelve y que ninguna prueba recorría. Se verificó que detectan una falla: con un cambio en el código que rompe el camino de cada una, fallan ([Pruebas_Mutacion_Clientes_14.md](Pruebas_Mutacion_Clientes_14.md)).

| Caso | Cambio en el código | Resultado |
|---|---|---|
| CP-1650 | La vista del alta no atrapa el rechazo del modelo | Falla |
| CP-1651 | La vista de la reserva no atrapa el rechazo del enlace al volver a abrirlo | Falla |

Como el código no cambia, no hay fase verde ni IMPL.
