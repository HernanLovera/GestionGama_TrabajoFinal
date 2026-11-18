# Pruebas — Fase verde 6 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el alta, la modificación y la baja, el hueco de la mutación 5 |
| **Pruebas** | Todas las del proyecto; detalle de CP-871 y CP-880 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_6.md](Pruebas_FRoja_Clientes_6.md) |
| **Cambio previo a esta ejecución** | Ninguno en el código del sistema: solo las pruebas ajustadas de la fase roja 6. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2177** |
| Pasaron (`.`) | **2171** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-871 (con los mensajes) | 6 | PASARON |
| CP-880 (con los mensajes) | 4 | PASARON |

**Interpretación.** El sistema ya hacía lo que piden los casos; la fase roja 6 mostró que las pruebas detectan el mutante que antes sobrevivía. La cantidad no cambia (2171): la verificación de los mensajes está dentro de las mismas pruebas. Las 6 omitidas son las mismas de las ejecuciones anteriores.
