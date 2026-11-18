# Pruebas — Mutación 7 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: la pantalla de usuarios (paso 5) y la de roles (paso 2 de roles) |
| **Pruebas** | `apps/usuarios/tests/test_usuarios.py` y `apps/roles/tests/test_vistas_roles.py` y `apps/usuarios/tests/test_menu.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_6.md](Pruebas_FVerde_Usuarios_6.md) |
| **Método** | 40 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**39 de 40 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| La vista de usuarios (acceso, filtro, búsqueda, orden, paginación, enlaces, ventana) | U01 a U12 | 12 |
| El formulario de usuarios | F01 a F03 | 3 |
| Las plantillas de usuarios y el menú | T01 a T13 | 13 |
| La pantalla de roles | R01 a R12 | 11 |

## 2. El que sobrevivió

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| R11 | La pestaña Usuarios de la pantalla de roles no lleva a ningún lado | La prueba encontraba el enlace a la pantalla de usuarios en el botón del menú lateral, no en la pestaña. | Hueco de las pruebas: las comprobaciones de las pestañas (CP-1071, CP-1073 y CP-1179) buscan solo fuera del menú; con el mismo problema, una pestaña activa sin marcar tampoco se habría detectado (mutación 8). |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_u5_*.txt`; runner `mutacion_usuarios5.py`).
