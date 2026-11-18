# Pruebas — Fase roja 5 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: confirmar o rechazar un registro (paso 6) |
| **Pruebas** | CP-1233 a CP-1241 (`apps/usuarios/tests/test_confirmar_registro.py`) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-643 a D-649) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de ese archivo, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 9 |
| Pasan | 0 |

## 2. Por qué fallan

| Motivo | Ejecuciones |
|---|---|
| No existen las direcciones de la confirmación y del rechazo (`usuarios:confirmar_solicitud`, `usuarios:aplicar_confirmar_solicitud`, `usuarios:rechazar_solicitud` y `usuarios:aplicar_rechazar_solicitud`) | 8 |
| El usuario pendiente todavía no tiene los botones "Confirmar registro" y "Rechazar registro" | 1 |

Falta implementar todo lo del paso.

**Corrección antes de implementar** (decisión del autor): la primera corrida mostró que `usuarios:confirmar_registro`, el nombre propuesto en D-649, ya era la confirmación del registro del solicitante (paso 4). Se cambiaron los nombres de las cuatro direcciones a `*_solicitud` en D-649 y en las pruebas, y se volvió a correr: el resultado es el de esta tabla.
