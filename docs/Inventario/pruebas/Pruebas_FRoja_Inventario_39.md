# Pruebas — Fase roja 39 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: la ventana del historial de un producto (CU-120), sin el botón Cerrar |
| **Pruebas** | `apps/inventario/tests/test_vistas_historial.py` (se modificó CP-553) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 21; D-290 y CP-553) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_39.md](Pruebas_FVerde_Inventario_39.md) |
| **Cambios en el proyecto** | Solo la prueba y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

El autor pidió que la ventana del historial se cierre solo con la X de la esquina, sin el botón Cerrar (D-290). A CP-553 se le agregó que la ventana no tenga ese botón. Se corrieron las pruebas de la ventana en una copia del proyecto, con la plantilla como estaba (con el botón).

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 1 |
| Pasaron | 0 |
| Fallaron | 1 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | FALLÓ | `assert '>cerrar</button>' not in ' <div class...div> </div> '` |

La falla se debe a la regla nueva: la ventana todavía tiene el botón Cerrar.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Inventario_40.md`).
