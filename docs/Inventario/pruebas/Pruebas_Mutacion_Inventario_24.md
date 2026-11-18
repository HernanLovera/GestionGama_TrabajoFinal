# Pruebas: verificación por mutación, Inventario, ejecución 24

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de inventario: fraccionamientos simultáneos con ventas |
| **Pruebas** | `apps/descuentos/tests`, `apps/inventario/tests/test_models.py`, `apps/inventario/tests/test_historial.py` y `apps/ventas/tests/test_registro.py` |
| **Fase verde** | [Pruebas_FVerde_Inventario_42.md](Pruebas_FVerde_Inventario_42.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas, se aplicó cada mutación por separado sobre lo que agregó D-341 en `fraccionar`. Después de cada una se corrieron las pruebas indicadas, deteniéndose en la primera falla (`-x`). Una mutación está detectada si algún caso que pasaba antes falla. Corrió junto con la ejecución 23 de descuentos ([Pruebas_Mutacion_Descuentos_23.md](../../Descuentos/pruebas/Pruebas_Mutacion_Descuentos_23.md)).

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Primer CP que la detecta | Resultado |
|---|---|---|---|---|
| F01 | no se bloquean los productos (sin `select_for_update`) | CP-632 a CP-634 | CP-632 | Detectada |
| F02 | no se toma el stock de la base | CP-632 a CP-634, CP-636 | CP-632 | Detectada |
| F03 | se toma de la base solo el stock del paquete | CP-633, CP-636 | CP-633 | Detectada |
| F04 | se toma de la base solo el stock del fraccionado | CP-632, CP-634, CP-636 | CP-632 | Detectada |
| F05 | se bloquea y se lee solo el paquete | CP-633 | CP-120 (`test_fraccionar`, falla al buscar el stock del fraccionado) | Detectada |
| F05b | se bloquea solo el paquete, y el stock del fraccionado se lee sin bloquearlo | CP-633 | CP-633 | Detectada |
| F06 | sin el control del fraccionado ausente (paquete no fraccionable) | CP-121 | CP-121 | Detectada |
| F07 | se bloquea en el orden inverso de la clave | — | — | Sobrevive |
| F08 | se bloquea sin ordenar | — | — | Sobrevive |

**9 de 11 detectadas.** F05b se agregó porque F05 se detectaba por una falla del código y no por la regla; corrió aparte, con `apps/inventario/tests/test_models.py`.

## 3. Mutaciones que sobreviven

F07 y F08 cambian el orden en que se toman los bloqueos. Ese orden no cambia ningún resultado: sirve para que una venta de la bolsa y su fraccionado y un fraccionamiento, que empiezan en el mismo instante, no queden esperándose el uno al otro (PostgreSQL cortaría a uno de los dos con un error). Que pase depende de que las dos operaciones tomen sus bloqueos en el mismo milisegundo, y una prueba no puede provocarlo siempre: una prueba así pasaría o fallaría al azar. Además, sin ordenar (F08), PostgreSQL suele devolver las filas en el orden de la clave, así que en la práctica es equivalente. Se mantiene el orden, igual que en la venta (D-332), como protección.
